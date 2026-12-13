#!/usr/bin/env python3
"""zynthian-ease releases (releases/README.md): the spec releases/release.yml resolved to commits,
dispatched to the builders (nura-builds, arch-builds), their reports evaluated, their build
manifests merged into releases/<release>.json and the ease-* tags set.

Subcommands (the workflows .github/workflows/release.yml and release-report.yml use them):

  resolve SPEC -o FILE        the spec with every ref resolved to a commit (git ls-remote)
  request RESOLVED -o FILE    the request: release name (ease-YYYY-MM-DD[-N], N past the taken
                              ones), key (the name; a dry run's: <name>.dry-<run id>), the spec's
                              commit, the components and builders
  payload REQUEST --builder NAME --report-to OWNER/REPO
                              the repository_dispatch body (ease-release) for one builder
  report PAYLOAD --state DIR  a builder's report (ease-built) checked and written to
                              DIR/<key>/<builder>.json
  evaluate KEYDIR             what to do with a release's state: wait, finish, failed or done
  merge KEYDIR -o FILE        the builders' manifests downloaded, checked against the request
                              (every component at the requested commit) and merged, with the
                              planned tags (schema 1, releases/README.md)
  tag MERGED                  the merged file's tags created (lightweight, GitHub API); never moves
                              a tag. --dry-run: only says what it would do
  result KEYDIR --status S    KEYDIR/result.json (released, dry-run, failed, stale)
  stale STATEDIR --hours N    the keys still waiting after N hours

The state of the releases in flight is the branch release-state (tools/release-state.sh): one
directory per key with request.json, one <builder>.json per report and result.json at the end.
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

SCHEMA = 1
# The repositories tagged at releases (the zynthian-ease stack; the user's choice, 2026-12-13),
# besides the builders' own repositories (nura-builds, arch-builds). EASE_TAG_TOKEN needs these.
TAGGED = {"hjanetzek/" + r for r in (
    "zynthian-ui", "zyncoder", "zynthian-webconf", "zynthian-packages", "uniwidgets",
    "jalv", "mdt-lv2", "anton-ctrl", "fm1player-zynthian")}
HEX40 = re.compile(r"[0-9a-f]{40}")
SLUG = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")
NAME = re.compile(r"ease-\d{4}-\d{2}-\d{2}(-\d+)?")
KEY = re.compile(r"ease-\d{4}-\d{2}-\d{2}(-\d+)?(\.dry-\d+)?")
COMPONENT = re.compile(r"[a-z0-9][a-z0-9._+-]*")
BUILDER = re.compile(r"[a-z0-9-]+")
ARCHES = {"aarch64", "x86_64", "armv7"}
STATUSES = {"success", "failure", "cancelled"}


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def die(msg):
    sys.exit(f"ease-release: {msg}")


def load(path):
    with open(path) as f:
        return json.load(f)


def dump(obj, path):
    out = open(path, "w") if path and path != "-" else sys.stdout
    json.dump(obj, out, indent=1)
    out.write("\n")
    if out is not sys.stdout:
        out.close()


# ---------------------------------------------------------------------------------------------
# resolve

def read_spec(path):
    """the spec (YAML), checked: {release, components: {name: {repo, ref}}, builders: {...}}"""
    import yaml
    with open(path) as f:
        spec = yaml.safe_load(f)
    problems = []
    if not isinstance(spec, dict) or spec.get("schema") != 1:
        die(f"{path}: not a release spec (schema: 1)")
    rel = spec.get("release")
    if rel not in (None, "") and not (isinstance(rel, str) and NAME.fullmatch(rel)):
        problems.append(f"release: {rel!r} isn't ease-YYYY-MM-DD[-N]")
    comps = spec.get("components")
    if not isinstance(comps, dict) or not comps:
        problems.append("components: none")
        comps = {}
    for name, c in comps.items():
        if not COMPONENT.fullmatch(str(name)):
            problems.append(f"components: {name!r}: not a package name")
        if not isinstance(c, dict) or not SLUG.fullmatch(str(c.get("repo", ""))) or not c.get("ref"):
            problems.append(f"components: {name}: needs repo (owner/name) and ref")
    builders = spec.get("builders")
    if not isinstance(builders, dict) or not builders:
        problems.append("builders: none")
        builders = {}
    for name, b in builders.items():
        if not BUILDER.fullmatch(str(name)) or not isinstance(b, dict) or not SLUG.fullmatch(str(b.get("repo", ""))):
            problems.append(f"builders: {name}: needs repo (owner/name)")
            continue
        arches = b.get("arches") or []
        if not arches or not set(arches) <= ARCHES:
            problems.append(f"builders: {name}: arches {arches} (of {sorted(ARCHES)})")
        images = b.get("images") or {}
        if not isinstance(images, dict) or not set(images) <= set(arches) or not all(
                isinstance(v, list) and all(re.fullmatch(r"[a-z0-9-]+", str(d)) for d in v) for v in images.values()):
            problems.append(f"builders: {name}: images must map its arches to device lists")
    if problems:
        die(f"{path}:\n  " + "\n  ".join(problems))
    return spec


def ls_remote(url, ref):
    """the commit of a tag (peeled) or branch, or None"""
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        out = subprocess.run(["git", "ls-remote", url, ref, f"refs/tags/{ref}^{{}}"],
                             capture_output=True, timeout=60, env=env).stdout.decode()
    except subprocess.TimeoutExpired:
        return None
    refs = dict((r, s) for s, r in (ln.split("\t", 1) for ln in out.splitlines() if "\t" in ln))
    for r in (f"refs/tags/{ref}^{{}}", f"refs/tags/{ref}", f"refs/heads/{ref}", ref):
        if r in refs:
            return refs[r]
    return None


def resolve_spec(spec, lookup=ls_remote):
    comps, problems = {}, []
    for name, c in sorted(spec["components"].items()):
        ref = str(c["ref"])
        commit = ref if HEX40.fullmatch(ref) else lookup(f"https://github.com/{c['repo']}", ref)
        if not commit:
            problems.append(f"{name}: {c['repo']} has no branch or tag {ref}")
        comps[name] = {"repo": c["repo"], "ref": ref, "commit": commit}
    if problems:
        die("unresolved:\n  " + "\n  ".join(problems))
    builders = {n: {"repo": b["repo"], "arches": list(b["arches"]), "images": dict(b.get("images") or {})}
                for n, b in sorted(spec["builders"].items())}
    return {"schema": SCHEMA, "release": spec.get("release") or None, "components": comps, "builders": builders}


def cmd_resolve(a):
    r = resolve_spec(read_spec(a.spec))
    dump(r, a.output)
    for n, c in r["components"].items():
        print(f"- {n}: {c['repo']} {c['ref']} -> {c['commit'][:12]}", file=sys.stderr)


# ---------------------------------------------------------------------------------------------
# request

def taken_names(releases_dir, state_dir, extra=()):
    """the release names in use: releases/<name>.json, the state's real requests unless they
    failed or went stale, and the extra ones (nura-builds' ease-* tags of the old release path)"""
    taken = set(extra)
    if releases_dir and os.path.isdir(releases_dir):
        taken |= {f[:-5] for f in os.listdir(releases_dir) if f.endswith(".json") and NAME.fullmatch(f[:-5])}
    if state_dir and os.path.isdir(state_dir):
        for key in os.listdir(state_dir):
            if not NAME.fullmatch(key):
                continue        # dry runs (<name>.dry-<run>) don't take names
            res = os.path.join(state_dir, key, "result.json")
            if os.path.exists(res) and load(res).get("status") in ("failed", "stale"):
                continue        # a failed release's name is free again
            taken.add(key)
    return taken


def pick_name(date, taken, wanted=None):
    if wanted:
        if wanted in taken:
            die(f"the spec's release name {wanted} is taken")
        return wanted
    base = f"ease-{date}"
    name, n = base, 1
    while name in taken:
        n += 1
        name = f"{base}-{n}"
    return name


def cmd_request(a):
    r = load(a.resolved)
    date = a.date or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    taken = taken_names(a.releases_dir, a.state_dir, a.taken or [])
    name = pick_name(date, taken, r.get("release"))
    key = f"{name}.dry-{a.run_id}" if a.dry_run else name
    req = {"schema": SCHEMA, "key": key, "release": name, "dry_run": a.dry_run, "date": now(),
           "spec": {"repo": a.spec_repo, "path": a.spec_path, "commit": a.spec_commit},
           "run": a.run, "components": r["components"], "builders": r["builders"]}
    dump(req, a.output)
    print(key)


def cmd_payload(a):
    req = load(a.request)
    b = req["builders"].get(a.builder) or die(f"no builder {a.builder}")
    dump({"event_type": "ease-release", "client_payload": {
        "release": req["release"], "key": req["key"], "dry_run": req["dry_run"],
        "spec": req["spec"]["commit"], "report_to": a.report_to, "components": req["components"],
        "builder": {"name": a.builder, "arches": b["arches"], "images": b["images"]}}}, "-")


# ---------------------------------------------------------------------------------------------
# reports and their evaluation

def check_report(p, req):
    """a builder's report (the ease-built payload) against the request; the problems"""
    problems = []
    b = req["builders"].get(p.get("builder"))
    if not b:
        return [f"builder {p.get('builder')!r} isn't one of {sorted(req['builders'])}"]
    if p.get("status") not in STATUSES:
        problems.append(f"status {p.get('status')!r}")
    if p.get("release") != req["release"] or p.get("dry_run") is not req["dry_run"]:
        problems.append("release or dry_run differ from the request")
    url = p.get("manifest_url") or ""
    want = f"https://github.com/{b['repo']}/releases/download/ease-manifests/{req['key']}.json"
    if url and url != want:
        problems.append(f"manifest_url {url}, expected {want}")
    if p.get("status") == "success" and not url:
        problems.append("success without a manifest")
    run = p.get("run_url") or ""
    if run and not run.startswith(f"https://github.com/{b['repo']}/actions/runs/"):
        problems.append(f"run_url {run}")
    return problems


def cmd_report(a):
    p = json.loads(open(a.payload).read())
    key = p.get("key", "")
    if not isinstance(key, str) or not KEY.fullmatch(key):
        die(f"key {key!r}")
    kdir = os.path.join(a.state, key)
    if not os.path.exists(os.path.join(kdir, "request.json")):
        die(f"no request {key} in the state (not ours, or the state was lost)")
    problems = check_report(p, load(os.path.join(kdir, "request.json")))
    if problems:
        die(f"{key}: report of {p.get('builder')}: " + "; ".join(problems))
    rec = {k: p.get(k) for k in ("release", "key", "builder", "status", "manifest_url", "run_url", "dry_run")}
    rec["received"] = now()
    dump(rec, os.path.join(kdir, f"{p['builder']}.json"))
    print(key)


def evaluate(kdir):
    req = load(os.path.join(kdir, "request.json"))
    res = os.path.join(kdir, "result.json")
    if os.path.exists(res) and load(res).get("status") in ("released", "dry-run"):
        return {"action": "done", "key": req["key"], "status": load(res)["status"]}
    reports, missing, failed = {}, [], []
    for b in sorted(req["builders"]):
        f = os.path.join(kdir, f"{b}.json")
        if not os.path.exists(f):
            missing.append(b)
            continue
        reports[b] = load(f)
        if reports[b]["status"] != "success":
            failed.append(b)
    action = "failed" if failed else "wait" if missing else "finish"
    return {"action": action, "key": req["key"], "release": req["release"], "dry_run": req["dry_run"],
            "missing": missing, "failed": failed,
            "runs": {b: r.get("run_url") for b, r in reports.items()}}


def cmd_evaluate(a):
    dump(evaluate(a.keydir), "-")


# ---------------------------------------------------------------------------------------------
# merge

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "zynthian-ease-release"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def merge(req, reports, manifests, finished_by=None):
    """the release file (schema 1): the request's components, each builder's report and manifest,
    the images, the planned tags; raises ValueError with the problems when a builder's manifest
    doesn't match the request"""
    problems, notes = [], []
    builders = {}
    for b, rep in sorted(reports.items()):
        m = manifests[b]
        want_repo = req["builders"][b]["repo"]
        if m.get("release") != req["release"]:
            problems.append(f"{b}: the manifest is of {m.get('release')}, not {req['release']}")
        if (m.get("builder") or {}).get("repo") != want_repo:
            problems.append(f"{b}: the manifest's builder is {(m.get('builder') or {}).get('repo')}, not {want_repo}")
        if bool(m.get("dry_run")) != req["dry_run"]:
            problems.append(f"{b}: dry_run {bool(m.get('dry_run'))} in the manifest")
        by_name = {c["name"]: c for c in m.get("components", [])}
        for name, c in sorted(req["components"].items()):
            got = by_name.get(name)
            if not got:
                msg = f"{b}: {name} isn't in the manifest (not published?)"
                (notes if req["dry_run"] else problems).append(msg)
            elif got.get("commit") != c["commit"]:
                problems.append(f"{b}: {name} built at {got.get('commit')}, requested {c['commit']}")
        notes += [f"{b}: {n}" for n in m.get("notes", [])]
        builders[b] = {"repo": want_repo, "commit": (m.get("builder") or {}).get("commit"),
                       "run": rep.get("run_url"), "manifest_url": rep.get("manifest_url"), "manifest": m}
    if problems:
        raise ValueError(problems)
    images = [{"builder": b, **{k: i.get(k) for k in ("name", "arch", "size", "sha256", "date")}}
              for b, x in builders.items() for i in x["manifest"].get("images", [])]
    out = {"schema": SCHEMA, "release": req["release"], "key": req["key"], "dry_run": req["dry_run"],
           "status": "dry-run" if req["dry_run"] else "released", "date": now(), "spec": req["spec"],
           "run": req.get("run"), "finished_by": finished_by, "components": req["components"],
           "builders": builders, "images": images,
           "tags": plan_tags(req["release"], req["components"], builders), "notes": notes}
    untagged = sorted({c["repo"] for c in req["components"].values() if c["repo"] not in TAGGED})
    if untagged:
        out["notes"].append("not tagged (not in the tagged set): " + ", ".join(untagged))
    return out


def plan_tags(release, components, builders):
    """<release> in each tagged repository at its commit, and in each builder's repository at the
    builder's commit; a repository with several commits in the release gets <release>-<component>
    at each (e.g. mdt-lv2: edrumsynth-lv2 and mdt-va-lv2)"""
    at = {}     # repo -> {commit: [names]}
    for name, c in components.items():
        if c["repo"] in TAGGED and c.get("commit"):
            at.setdefault(c["repo"], {}).setdefault(c["commit"], []).append(name)
    for b, x in builders.items():
        if x.get("commit"):
            at.setdefault(x["repo"], {}).setdefault(x["commit"], []).append(b)
    tags = []
    for repo, commits in sorted(at.items()):
        for commit, names in sorted(commits.items()):
            tag = release if len(commits) == 1 else f"{release}-{sorted(names)[0]}"
            tags.append({"repo": repo, "commit": commit, "tag": tag, "components": sorted(set(names))})
    return tags


def cmd_merge(a):
    req = load(os.path.join(a.keydir, "request.json"))
    reports = {b: load(os.path.join(a.keydir, f"{b}.json")) for b in req["builders"]}
    local = dict(s.split("=", 1) for s in a.manifest or [])
    manifests = {}
    for b, rep in reports.items():
        manifests[b] = load(local[b]) if b in local else fetch_json(rep["manifest_url"])
    try:
        out = merge(req, reports, manifests, a.finished_by)
    except ValueError as e:
        for p in e.args[0]:
            print(f"::error::{p}")
        sys.exit(1)
    dump(out, a.output)


# ---------------------------------------------------------------------------------------------
# tag

def api(method, path, token, body=None):
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
               "User-Agent": "zynthian-ease-release"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(f"https://api.github.com/{path}", method=method, headers=headers,
                                 data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except Exception:
            return e.code, {}


def existing_tag(repo, name, token):
    """(HTTP status, the commit the tag points to or None)"""
    st, ref = api("GET", f"repos/{repo}/git/ref/tags/{name}", token)
    if st != 200:
        return st, None
    sha = ref["object"]["sha"]
    if ref["object"]["type"] == "tag":
        _, tobj = api("GET", f"repos/{repo}/git/tags/{sha}", token)
        sha = tobj.get("object", {}).get("sha", sha)
    return st, sha


def cmd_tag(a):
    m = load(a.merged)
    token = os.environ.get(a.token_env, "")
    if not token and not a.dry_run:
        die(f"{a.token_env} is not set: no tags")
    failed = 0
    for t in m.get("tags", []):
        repo, commit, name = t["repo"], t["commit"], t["tag"]
        st, sha = existing_tag(repo, name, token)
        if st == 200 and sha == commit:
            t["result"] = "exists"
            print(f"{repo} {name}: already at {commit[:12]}")
            continue
        if st == 200:
            t["result"] = f"conflict: exists at {sha}"
            print(f"::warning::{repo}: tag {name} exists at {sha[:12]}, not {commit[:12]}: left as it is")
            failed += 1
            continue
        if st != 404:
            t["result"] = f"unreadable: HTTP {st}"
            print(f"::warning::{repo}: can't read tag {name} (HTTP {st}){'' if a.dry_run else ': skipped'}")
            failed += 1
            continue
        if a.dry_run:
            t["result"] = "would create"
            print(f"{repo} {name}: would be created at {commit[:12]} ({', '.join(t['components'])})")
            continue
        st, res = api("POST", f"repos/{repo}/git/refs", token, {"ref": f"refs/tags/{name}", "sha": commit})
        if st == 201:
            t["result"] = "created"
            print(f"{repo} {name}: created at {commit[:12]}")
        else:
            t["result"] = f"failed: HTTP {st} {res.get('message', '')}".strip()
            print(f"::warning::{repo}: tag {name} at {commit[:12]} not created (HTTP {st}: {res.get('message', '')})")
            failed += 1
    dump(m, a.merged)
    if failed and a.strict:
        sys.exit(1)


# ---------------------------------------------------------------------------------------------
# result, stale

def cmd_result(a):
    detail = json.loads(a.detail) if a.detail else None
    dump({"status": a.status, "date": now(), "run": a.run, "detail": detail},
         os.path.join(a.keydir, "result.json"))


def stale(state_dir, hours, at=None):
    at = at or datetime.datetime.now(datetime.timezone.utc)
    out = []
    for key in sorted(os.listdir(state_dir)) if os.path.isdir(state_dir) else []:
        kdir = os.path.join(state_dir, key)
        if not KEY.fullmatch(key) or os.path.exists(os.path.join(kdir, "result.json")):
            continue
        rf = os.path.join(kdir, "request.json")
        if not os.path.exists(rf):
            continue
        date = datetime.datetime.strptime(load(rf)["date"], "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=datetime.timezone.utc)
        if at - date > datetime.timedelta(hours=hours):
            out.append(key)
    return out


def cmd_stale(a):
    for k in stale(a.statedir, a.hours):
        print(k)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("resolve")
    s.add_argument("spec")
    s.add_argument("-o", "--output", default="-")
    s = sub.add_parser("request")
    s.add_argument("resolved")
    s.add_argument("--releases-dir", default="releases")
    s.add_argument("--state-dir")
    s.add_argument("--taken", nargs="*", help="more names in use")
    s.add_argument("--date", help="YYYY-MM-DD (default: today, UTC)")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--run-id", default=os.environ.get("GITHUB_RUN_ID", "0"))
    s.add_argument("--run", help="the run's URL")
    s.add_argument("--spec-repo", default=os.environ.get("GITHUB_REPOSITORY", "hjanetzek/zynthian-ease"))
    s.add_argument("--spec-path", default="releases/release.yml")
    s.add_argument("--spec-commit", default=os.environ.get("GITHUB_SHA"))
    s.add_argument("-o", "--output", required=True)
    s = sub.add_parser("payload")
    s.add_argument("request")
    s.add_argument("--builder", required=True)
    s.add_argument("--report-to", default=os.environ.get("GITHUB_REPOSITORY", "hjanetzek/zynthian-ease"))
    s = sub.add_parser("report")
    s.add_argument("payload", help="the client_payload (JSON file)")
    s.add_argument("--state", required=True)
    s = sub.add_parser("evaluate")
    s.add_argument("keydir")
    s = sub.add_parser("merge")
    s.add_argument("keydir")
    s.add_argument("--manifest", action="append", metavar="BUILDER=PATH", help="a local manifest (tests)")
    s.add_argument("--finished-by", help="the run's URL")
    s.add_argument("-o", "--output", default="-")
    s = sub.add_parser("tag")
    s.add_argument("merged")
    s.add_argument("--token-env", default="EASE_TAG_TOKEN")
    s.add_argument("--dry-run", action="store_true", help="only read: what would be created")
    s.add_argument("--strict", action="store_true", help="exit 1 when a tag couldn't be made")
    s = sub.add_parser("result")
    s.add_argument("keydir")
    s.add_argument("--status", required=True, choices=["released", "dry-run", "failed", "stale"])
    s.add_argument("--detail", help="JSON")
    s.add_argument("--run")
    s = sub.add_parser("stale")
    s.add_argument("statedir")
    s.add_argument("--hours", type=float, default=30)
    a = p.parse_args()
    globals()["cmd_" + a.cmd](a)


if __name__ == "__main__":
    main()
