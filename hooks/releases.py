"""MkDocs hook: the Releases page from releases/*.json (schema 1).

docs/releases.md holds the page's introduction and the marker RELEASES_MARKER; this hook replaces
the marker with one section per release, newest first. Any page may also hold CURRENT_MARKER,
which becomes a line naming the newest release with a link to its section. A newly committed
releases/<release>.json shows up on the next build without editing a page.

The file format: releases/README.md ("Reading <release>.json") and nura-builds'
docs/release-manifest.md. Only the standard library is used.
"""

import json
import logging
import os
import posixpath
from collections import OrderedDict
from datetime import datetime

log = logging.getLogger("mkdocs.hooks.releases")

RELEASES_MARKER = "<!-- ease:releases -->"
CURRENT_MARKER = "<!-- ease:current-release -->"
RELEASES_PAGE = "releases.md"
GH = "https://github.com"

# Components with a changelog in their repository, linked at the release's tag (path in the repo)
CHANGELOGS = {
    "hjanetzek/zynthian-ui": "docs/changelog/",
}
BUILDER_NAMES = {"nura": "Nura (nura-builds)", "arch": "Arch Linux (arch-builds)"}
BUILDER_SHORT = {"nura": "Nura", "arch": "Arch"}


def _builders(rel):
    """The release's builders as (name, builder), the known ones first (nura, arch)."""
    b = rel.get("builders") or {}
    order = list(BUILDER_NAMES) + sorted(k for k in b if k not in BUILDER_NAMES)
    return [(k, b[k]) for k in order if k in b]

_releases = None


def _root(config):
    return os.path.dirname(os.path.abspath(config["config_file_path"]))


def _load(config):
    rels = []
    d = os.path.join(_root(config), "releases")
    if not os.path.isdir(d):
        return rels
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".json"):
            continue
        path = os.path.join(d, fn)
        try:
            with open(path, encoding="utf-8") as f:
                rel = json.load(f)
        except (OSError, ValueError) as e:
            log.warning("releases/%s: not readable: %s", fn, e)
            continue
        if rel.get("schema") != 1:
            log.warning("releases/%s: schema %r, expected 1: left out", fn, rel.get("schema"))
            continue
        if rel.get("dry_run"):
            continue
        rels.append(rel)
    rels.sort(key=lambda r: (r.get("date") or "", r.get("release") or ""), reverse=True)
    return rels


def on_config(config):
    global _releases
    _releases = _load(config)
    return config


def on_serve(server, config, builder):
    server.watch(os.path.join(_root(config), "releases"))
    return server


# --- formatting helpers ---


def _date(s, time=True):
    if not s:
        return "?"
    try:
        dt = datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return s
    return dt.strftime("%Y-%m-%d %H:%M UTC" if time else "%Y-%m-%d")


def _size(n):
    if not isinstance(n, (int, float)):
        return "?"
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1000 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.2f} {unit}"
        n /= 1000.0


def _repo_url(repo):
    """'hjanetzek/x' or a full URL -> URL."""
    if not repo:
        return None
    return repo if "://" in repo else f"{GH}/{repo}"


def _repo_name(repo):
    url = _repo_url(repo)
    for prefix in ("https://github.com/", "https://codeberg.org/"):
        if url.startswith(prefix):
            return url[len(prefix):]
    return url


def _commit_link(repo, commit):
    if not commit:
        return "–"
    url = _repo_url(repo)
    short = f"`{commit[:8]}`"
    if url and (url.startswith(GH) or url.startswith("https://codeberg.org/")):
        return f"[{short}]({url}/commit/{commit})"
    return short


def _cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def _versions(packages, only=None):
    """{version: [arch, ...]} of the packages named `only` (or all names), in arch order."""
    out = OrderedDict()
    for p in sorted(packages or [], key=lambda p: (p.get("arch") or "", p.get("name") or "")):
        if only and p.get("name") != only:
            continue
        out.setdefault(p.get("version") or "?", [])
        if p.get("arch") not in out[p.get("version") or "?"]:
            out[p.get("version") or "?"].append(p.get("arch"))
    return out


def _versions_text(packages, only=None, all_arches=None):
    """`version` per architecture; the architectures only when they differ or not all were built."""
    v = _versions(packages, only)
    if len(v) == 1 and all_arches and sorted(a for a in next(iter(v.values())) if a) == sorted(all_arches):
        return f"`{next(iter(v))}`"
    return "<br>".join(f"`{ver}` ({' '.join(a for a in arches if a)})" for ver, arches in v.items())


def _arches(rel, bname):
    return ((rel.get("builders") or {}).get(bname, {}).get("manifest") or {}).get("arches") or []


def _main_package(comp):
    names = [p.get("name") for p in comp.get("packages") or []]
    if comp.get("name") in names:
        return comp["name"]
    return names[0] if names else None


def _indent(text, n=4):
    pad = " " * n
    return "\n".join(pad + line if line else line for line in text.split("\n"))


# --- the page ---


def _builder_components(rel):
    """{builder: {component name: component}} from the builders' manifests."""
    out = OrderedDict()
    for bname, b in _builders(rel):
        m = b.get("manifest") or {}
        out[bname] = OrderedDict((c.get("name"), c) for c in m.get("components") or [])
    return out


def _tag_for(rel, comp_name):
    for t in rel.get("tags") or []:
        if comp_name in (t.get("components") or []):
            return t
    return None


def _tag_cell(rel, tag):
    """The tag as a link; a tag named like the release shows as "tag", others by their suffix."""
    if not tag:
        return "–"
    name = rel.get("release") or ""
    t = tag["tag"]
    text = "tag" if t == name else f"`{t[len(name):]}`" if t.startswith(name) else f"`{t}`"
    # "created" or "exists" (at this commit); "conflict: ...", "failed: ..." etc.: not set here
    if tag.get("result") in ("created", "exists"):
        return f"[{text}]({_repo_url(tag['repo'])}/tree/{t} \"{t}\")"
    return f"{text} ({_cell(tag.get('result'))})"


def _components_table(rel, bcomps):
    names = list(bcomps)
    head = " | ".join(BUILDER_SHORT.get(b, b) + " version" for b in names)
    lines = [
        f"| Component | Commit | Tag | {head} |",
        "|---|---|---|" + "---|" * len(names),
    ]
    for name, c in sorted((rel.get("components") or {}).items()):
        repo = c.get("repo")
        url = _repo_url(repo)
        tag = _tag_for(rel, name)
        comp = f"**{_cell(name)}**<br>[{_cell(repo)}]({url})"
        cl = CHANGELOGS.get(repo)
        if cl and tag:
            comp += f"<br>[changelog]({url}/tree/{tag['tag']}/{cl})"
        commit = _commit_link(repo, c.get("commit"))
        ref = c.get("ref")
        if ref and ref != c.get("commit"):
            commit += f"<br>`{_cell(ref)}`"
        pk = []
        for bname in names:
            bc = bcomps[bname].get(name)
            pk.append(_versions_text(bc["packages"], _main_package(bc), _arches(rel, bname))
                      if bc and bc.get("packages") else "–")
        lines.append(f"| {comp} | {commit} | {_tag_cell(rel, tag)} | {' | '.join(pk)} |")
    return "\n".join(lines)


def _builders_table(rel):
    lines = ["| Builder | Commit | Tag | Architectures | Run | Build manifest |", "|---|---|---|---|---|---|"]
    for bname, b in _builders(rel):
        m = b.get("manifest") or {}
        tag_cell = _tag_cell(rel, _tag_for(rel, bname))
        runs = [f"[release]({b['run']})"] if b.get("run") else []
        for r in (m.get("builder") or {}).get("runs") or []:
            if r.get("run"):
                runs.append(f"[{r.get('arch')}]({r['run']})")
        man = f"[{_repo_name(b.get('repo'))}]({b['manifest_url']})" if b.get("manifest_url") else "–"
        lines.append(
            f"| {BUILDER_NAMES.get(bname, bname)} | {_commit_link(b.get('repo'), b.get('commit'))} | "
            f"{tag_cell} | {' '.join(m.get('arches') or []) or '–'} | {', '.join(runs) or '–'} | {man} |"
        )
    return "\n".join(lines)


def _images_table(rel):
    images = rel.get("images") or []
    if not images:
        return "No images in this release."
    lines = ["| Image | Arch | Size | Date | sha256 |", "|---|---|---|---|---|"]
    for im in images:
        b = (rel.get("builders") or {}).get(im.get("builder")) or {}
        repo = b.get("repo") or "hjanetzek/nura-builds"
        # nura-builds publishes the release's images to its release zynthian-latest
        # (releases/README.md, "Images"); newer builds replace them there.
        link = f"{_repo_url(repo)}/releases/download/zynthian-latest/{im.get('name')}"
        lines.append(
            f"| [`{_cell(im.get('name'))}`]({link}) | {im.get('arch') or '?'} | {_size(im.get('size'))} | "
            f"{_date(im.get('date'))} | `{im.get('sha256') or '?'}` |"
        )
    return "\n".join(lines)


def _all_components(rel, bname, comps):
    lines = [
        "| Component | From | Source | Commit | Recipe | Packages |",
        "|---|---|---|---|---|---|",
    ]
    for name in sorted(comps):
        c = comps[name]
        repo = c.get("repo")
        url = _repo_url(repo)
        src = f"[{_cell(_repo_name(repo))}]({url})" if url and "://" in url else _cell(repo or "–")
        ref = f" (`{_cell(c['ref'])}`)" if c.get("ref") else ""
        pk = _versions_text(c.get("packages"), _main_package(c), _arches(rel, bname))
        n_sub = len({p.get("name") for p in c.get("packages") or []})
        if n_sub > 1:
            pk += f" + {n_sub - 1} subpackage{'s' if n_sub > 2 else ''}"
        lines.append(
            f"| {_cell(name)} | {_cell(c.get('from') or '?')} | {src}{ref} | "
            f"{_commit_link(repo, c.get('commit'))} | `{_cell(c.get('recipe_version') or '–')}` | {pk or '–'} |"
        )
    title = f"All {len(comps)} components built by {BUILDER_NAMES.get(bname, bname)}"
    return f'??? note "{title}"\n\n' + _indent("\n".join(lines)) + "\n"


def _tags_list(rel):
    tags = rel.get("tags") or []
    if not tags:
        return ""
    lines = ["| Repository | Tag | Commit | Result |", "|---|---|---|---|"]
    for t in tags:
        lines.append(
            f"| [{_cell(t.get('repo'))}]({_repo_url(t.get('repo'))}) | "
            f"[`{_cell(t.get('tag'))}`]({_repo_url(t.get('repo'))}/tree/{t.get('tag')}) | "
            f"{_commit_link(t.get('repo'), t.get('commit'))} | {_cell(t.get('result') or '?')} |"
        )
    return f'??? note "The {len(tags)} tags"\n\n' + _indent("\n".join(lines)) + "\n"


def _release_section(rel, newest):
    name = rel.get("release") or rel.get("key") or "?"
    spec = rel.get("spec") or {}
    out = [f"## {name} {{ #{name} }}", ""]
    status = rel.get("status") or "?"
    facts = [f"**Status**: {status}{' (the current release)' if newest else ''}",
             f"**Finished**: {_date(rel.get('date'))}"]
    if spec.get("commit"):
        spec_url = f"{_repo_url(spec.get('repo'))}/blob/{spec['commit']}/{spec.get('path', 'releases/release.yml')}"
        facts.append(f"**Spec**: [{spec.get('path', 'release.yml')} at `{spec['commit'][:10]}`]({spec_url})")
    runs = []
    if rel.get("run"):
        runs.append(f"[request]({rel['run']})")
    if rel.get("finished_by"):
        runs.append(f"[finish]({rel['finished_by']})")
    if runs:
        facts.append("**Runs**: " + ", ".join(runs))
    facts.append(f"**Manifest**: [releases/{name}.json]({GH}/hjanetzek/zynthian-ease/blob/main/releases/{name}.json)")
    out += [" · ".join(facts), ""]

    bcomps = _builder_components(rel)
    out += ["### Components", "",
            "The components of the release's spec at the commits both builders built (with the "
            "branch or tag the spec named), the tag the release set there, and the main package's "
            "version per builder (per architecture where they differ).", "",
            _components_table(rel, bcomps), ""]

    out += ["### Images", "", _images_table(rel), ""]
    if rel.get("images"):
        out += ['!!! note "Download links"',
                "    The images are published in nura-builds' release `zynthian-latest`, which newer "
                "builds replace (every zynthian-ui `main` push, the weekly build). Compare the "
                "sha256: a different one is a newer build, not this release's image.", ""]

    out += ["### Builders", "", _builders_table(rel), ""]
    for bname, comps in bcomps.items():
        if comps:
            out += [_all_components(rel, bname, comps)]
    tl = _tags_list(rel)
    if tl:
        out += [tl]

    notes = list(rel.get("notes") or [])
    out += ["### Notes", ""]
    if notes:
        out += [f"- {_cell(n)}" for n in notes]
    else:
        out += ["None."]
    out += [""]
    return "\n".join(out)


def _releases_markdown():
    if not _releases:
        return "No release yet."
    out = []
    if len(_releases) > 1:
        out += ["| Release | Finished | Status |", "|---|---|---|"]
        for r in _releases:
            n = r.get("release")
            out.append(f"| [{n}](#{n}) | {_date(r.get('date'), False)} | {r.get('status') or '?'} |")
        out += [""]
    for i, r in enumerate(_releases):
        out.append(_release_section(r, i == 0))
    return "\n".join(out)


def _current_line(page):
    if not _releases:
        return "No release yet."
    r = _releases[0]
    n = r.get("release")
    here = posixpath.dirname(page.file.src_uri)
    link = posixpath.relpath(RELEASES_PAGE, here or ".")
    return f"The current release: **[{n}]({link}#{n})** ({_date(r.get('date'), False)})."


def on_page_markdown(markdown, page, config, files):
    if CURRENT_MARKER in markdown:
        markdown = markdown.replace(CURRENT_MARKER, _current_line(page))
    if page.file.src_uri == RELEASES_PAGE and RELEASES_MARKER in markdown:
        markdown = markdown.replace(RELEASES_MARKER, _releases_markdown())
    return markdown
