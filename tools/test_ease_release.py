#!/usr/bin/env python3
"""Tests of tools/ease-release.py: python3 tools/test_ease_release.py [-v]

Offline by default. EASE_LIVE=1: also resolve releases/release.yml against the live repositories
(git ls-remote, read-only). EASE_NURA_MANIFEST / EASE_ARCH_MANIFEST: two real build manifests
(e.g. nura-builds' ease-2026-12-13.json and arch-builds' arch-2026-12-13.json) for the merge test.
"""

import copy
import datetime
import importlib.util
import json
import os
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("ease_release", os.path.join(HERE, "ease-release.py"))
er = importlib.util.module_from_spec(spec)
spec.loader.exec_module(er)

A = "a" * 40
B = "b" * 40
C = "c" * 40
N1 = "1" * 40
N2 = "2" * 40


def put(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f)


def request(dry=False, key="ease-2026-12-14", components=None):
    return {"schema": 1, "key": key, "release": "ease-2026-12-14", "dry_run": dry, "date": "2026-12-14T10:00:00Z",
            "spec": {"repo": "hjanetzek/zynthian-ease", "path": "releases/release.yml", "commit": C},
            "run": "https://github.com/hjanetzek/zynthian-ease/actions/runs/1",
            "components": components or {
                "zynthian-ui": {"repo": "hjanetzek/zynthian-ui", "ref": "main", "commit": A},
                "edrumsynth-lv2": {"repo": "hjanetzek/mdt-lv2", "ref": "main", "commit": A},
                "mdt-va-lv2": {"repo": "hjanetzek/mdt-lv2", "ref": B, "commit": B},
                "other": {"repo": "someone/other", "ref": "x", "commit": C}},
            "builders": {"nura": {"repo": "hjanetzek/nura-builds", "arches": ["x86_64"], "images": {"x86_64": ["qemu-amd64"]}},
                         "arch": {"repo": "hjanetzek/arch-builds", "arches": ["x86_64"], "images": {}}}}


def manifest(builder_repo, commit, comps, dry=False):
    m = {"schema": 1, "release": "ease-2026-12-14", "builder": {"repo": builder_repo, "commit": commit},
         "components": [{"name": n, "commit": c} for n, c in comps.items()], "images": [], "notes": ["n"]}
    if dry:
        m["dry_run"] = True
    return m


def report(b, status="success", key="ease-2026-12-14", dry=False):
    repo = {"nura": "hjanetzek/nura-builds", "arch": "hjanetzek/arch-builds"}[b]
    return {"release": "ease-2026-12-14", "key": key, "builder": b, "status": status, "dry_run": dry,
            "manifest_url": f"https://github.com/{repo}/releases/download/ease-manifests/{key}.json",
            "run_url": f"https://github.com/{repo}/actions/runs/5"}


class Spec(unittest.TestCase):
    def test_spec_resolves(self):
        s = er.read_spec(os.path.join(ROOT, "releases", "release.yml"))
        calls = []

        def lookup(url, ref):
            calls.append((url, ref))
            return "f" * 40
        r = er.resolve_spec(s, lookup)
        self.assertEqual(set(r["builders"]), {"nura", "arch"})
        self.assertEqual(r["components"]["mdt-va-lv2"]["commit"], "c25cd617ecbf4d72d15358a3a4d4b28a2830fd9b")
        self.assertNotIn(("https://github.com/hjanetzek/mdt-lv2", "c25cd617ecbf4d72d15358a3a4d4b28a2830fd9b"), calls)
        self.assertEqual(r["components"]["uniwidgets"], {"repo": "hjanetzek/uniwidgets", "ref": "v0.2.0", "commit": "f" * 40})
        # every component in the tagged set
        self.assertTrue(all(c["repo"] in er.TAGGED for c in r["components"].values()))

    def test_unresolved_fails(self):
        s = er.read_spec(os.path.join(ROOT, "releases", "release.yml"))
        with self.assertRaises(SystemExit):
            er.resolve_spec(s, lambda url, ref: None)

    @unittest.skipUnless(os.environ.get("EASE_LIVE"), "EASE_LIVE=1: git ls-remote")
    def test_live(self):
        r = er.resolve_spec(er.read_spec(os.path.join(ROOT, "releases", "release.yml")))
        for n, c in r["components"].items():
            print(f"  {n}: {c['repo']} {c['ref']} -> {c['commit']}")
        self.assertEqual(r["components"]["uniwidgets"]["commit"], "8ef3fde5d420bc6960dabe53b9f28d0b7e6fc868")


class Names(unittest.TestCase):
    def test_pick(self):
        with tempfile.TemporaryDirectory() as d:
            rel, st = os.path.join(d, "releases"), os.path.join(d, "state")
            os.makedirs(rel)
            put(os.path.join(rel, "ease-2026-12-14.json"), {})
            put(os.path.join(rel, "README.md"), "")
            for key, status in (("ease-2026-12-14-2", None), ("ease-2026-12-14-3", "failed"),
                                ("ease-2026-12-14-4.dry-99", None), ("ease-2026-12-14-5", "released")):
                os.makedirs(os.path.join(st, key))
                if status:
                    put(os.path.join(st, key, "result.json"), {"status": status})
            taken = er.taken_names(rel, st, ["ease-2026-12-13"])
            self.assertEqual(taken, {"ease-2026-12-13", "ease-2026-12-14", "ease-2026-12-14-2", "ease-2026-12-14-5"})
            self.assertEqual(er.pick_name("2026-12-14", taken), "ease-2026-12-14-3")
            self.assertEqual(er.pick_name("2026-12-15", taken), "ease-2026-12-15")
            self.assertEqual(er.pick_name("2026-12-14", taken, "ease-2026-12-20"), "ease-2026-12-20")
            with self.assertRaises(SystemExit):
                er.pick_name("2026-12-14", taken, "ease-2026-12-14-2")


class Reports(unittest.TestCase):
    def test_check(self):
        req = request()
        self.assertEqual(er.check_report(report("nura"), req), [])
        bad = report("nura")
        bad["manifest_url"] = "https://evil.example/x.json"
        self.assertTrue(er.check_report(bad, req))
        bad = report("nura", dry=True)
        self.assertTrue(er.check_report(bad, req))
        bad = report("nura")
        bad["builder"] = "x"
        self.assertTrue(er.check_report(bad, req))
        bad = report("nura", status="failure")
        bad["manifest_url"] = ""
        self.assertEqual(er.check_report(bad, req), [])

    def test_evaluate(self):
        with tempfile.TemporaryDirectory() as d:
            put(os.path.join(d, "request.json"), request())
            self.assertEqual(er.evaluate(d)["action"], "wait")
            put(os.path.join(d, "nura.json"), report("nura"))
            e = er.evaluate(d)
            self.assertEqual((e["action"], e["missing"]), ("wait", ["arch"]))
            put(os.path.join(d, "arch.json"), report("arch", "failure"))
            self.assertEqual(er.evaluate(d)["action"], "failed")
            put(os.path.join(d, "arch.json"), report("arch"))
            self.assertEqual(er.evaluate(d)["action"], "finish")
            put(os.path.join(d, "result.json"), {"status": "released"})
            self.assertEqual(er.evaluate(d)["action"], "done")

    def test_stale(self):
        with tempfile.TemporaryDirectory() as d:
            for key, done in (("ease-2026-12-14", False), ("ease-2026-12-15", True), ("ease-2026-12-16", False)):
                os.makedirs(os.path.join(d, key))
                r = request(key=key)
                r["date"] = key[5:] + "T10:00:00Z"
                put(os.path.join(d, key, "request.json"), r)
                if done:
                    put(os.path.join(d, key, "result.json"), {"status": "released"})
            at = datetime.datetime(2026, 12, 16, 12, tzinfo=datetime.timezone.utc)
            self.assertEqual(er.stale(d, 30, at), ["ease-2026-12-14"])


class Merge(unittest.TestCase):
    def test_merge_and_tags(self):
        req = request()
        comps = {n: c["commit"] for n, c in req["components"].items()}
        ms = {"nura": manifest("hjanetzek/nura-builds", N1, comps), "arch": manifest("hjanetzek/arch-builds", N2, comps)}
        reps = {"nura": report("nura"), "arch": report("arch")}
        out = er.merge(req, reps, ms, "run")
        self.assertEqual(out["status"], "released")
        tags = {(t["repo"], t["tag"]): t["commit"] for t in out["tags"]}
        self.assertEqual(tags, {
            ("hjanetzek/arch-builds", "ease-2026-12-14"): N2,
            ("hjanetzek/nura-builds", "ease-2026-12-14"): N1,
            ("hjanetzek/mdt-lv2", "ease-2026-12-14-edrumsynth-lv2"): A,
            ("hjanetzek/mdt-lv2", "ease-2026-12-14-mdt-va-lv2"): B,
            ("hjanetzek/zynthian-ui", "ease-2026-12-14"): A})
        self.assertTrue(any("someone/other" in n for n in out["notes"]))

    def test_mismatch(self):
        req = request()
        comps = {n: c["commit"] for n, c in req["components"].items()}
        wrong = dict(comps, **{"zynthian-ui": B})
        ms = {"nura": manifest("hjanetzek/nura-builds", N1, comps), "arch": manifest("hjanetzek/arch-builds", N2, wrong)}
        with self.assertRaises(ValueError) as e:
            er.merge(req, {"nura": report("nura"), "arch": report("arch")}, ms)
        self.assertIn("arch: zynthian-ui built at", e.exception.args[0][0])
        # a component missing: an error, in a dry run a note
        less = {n: c for n, c in comps.items() if n != "other"}
        ms["arch"] = manifest("hjanetzek/arch-builds", N2, less)
        with self.assertRaises(ValueError):
            er.merge(req, {"nura": report("nura"), "arch": report("arch")}, ms)
        dreq = request(dry=True, key="ease-2026-12-14.dry-7")
        dms = {"nura": manifest("hjanetzek/nura-builds", N1, comps, True),
               "arch": manifest("hjanetzek/arch-builds", N2, less, True)}
        out = er.merge(dreq, {"nura": report("nura", key=dreq["key"], dry=True),
                              "arch": report("arch", key=dreq["key"], dry=True)}, dms)
        self.assertEqual(out["status"], "dry-run")
        self.assertTrue(any("other isn't in the manifest" in n for n in out["notes"]))

    @unittest.skipUnless(os.environ.get("EASE_NURA_MANIFEST") and os.environ.get("EASE_ARCH_MANIFEST"),
                         "EASE_NURA_MANIFEST, EASE_ARCH_MANIFEST: real build manifests")
    def test_real_manifests(self):
        nura = er.load(os.environ["EASE_NURA_MANIFEST"])
        arch = er.load(os.environ["EASE_ARCH_MANIFEST"])
        s = er.read_spec(os.path.join(ROOT, "releases", "release.yml"))
        by = {c["name"]: c for c in nura["components"]}
        # the request: the spec's components at the commits nura-builds built (that manifest's)
        comps = {n: {"repo": c["repo"], "ref": str(c["ref"]), "commit": by[n]["commit"]} for n, c in s["components"].items()}
        req = request(components=comps)
        req["release"] = req["key"] = nura["release"]
        for m in (nura, arch):
            m.pop("tags", None)
        arch = dict(arch, release=nura["release"])
        reps = {b: dict(report(b, key=nura["release"]), release=nura["release"]) for b in ("nura", "arch")}
        # arch-builds' webconf recipe was behind on 2026-12-13: the merge must refuse
        with self.assertRaises(ValueError) as e:
            er.merge(req, reps, {"nura": nura, "arch": arch})
        print("\n  refused:", *e.exception.args[0], sep="\n   ")
        fixed = copy.deepcopy(arch)
        for c in fixed["components"]:
            if c["name"] in comps:
                c["commit"] = comps[c["name"]]["commit"]
        out = er.merge(req, reps, {"nura": nura, "arch": fixed}, "run")
        print("  tags:")
        for t in out["tags"]:
            print(f"   {t['repo']} {t['tag']} {t['commit'][:12]} {t['components']}")
        print("  images:", [i["name"] for i in out["images"]])
        names = {(t["repo"], t["tag"]) for t in out["tags"]}
        self.assertIn(("hjanetzek/mdt-lv2", f"{nura['release']}-edrumsynth-lv2"), names)
        self.assertIn(("hjanetzek/zynthian-ui", nura["release"]), names)
        self.assertIn(("hjanetzek/arch-builds", nura["release"]), names)
        self.assertNotIn("hjanetzek/linux", {t["repo"] for t in out["tags"]})
        self.assertEqual(len(out["images"]), 2)


if __name__ == "__main__":
    unittest.main()
