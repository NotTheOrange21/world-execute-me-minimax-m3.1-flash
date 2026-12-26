#!/usr/bin/env python3
"""Automated validation and unit tests for data invariants, generators, and gates."""
import ast
import base64
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
MV = ROOT / "mv"

sys.path.insert(0, str(HERE))
import parse_lyrics  # noqa: E402

CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
CJK_ALL_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\u3000-\u303f\uff00-\uffef]")


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def norm_nl(text):
    return text.replace("\r\n", "\n")


class TestBeatgridInvariants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bg = load_json(ROOT / "beatgrid.json")

    def test_root_and_work_copies_match(self):
        self.assertEqual(
            (ROOT / "beatgrid.json").read_bytes(),
            (HERE / "beatgrid.json").read_bytes(),
        )

    def test_required_keys_and_scalars(self):
        for key in (
            "duration",
            "sampleRate",
            "bpm",
            "bpmMeasured",
            "beatInterval",
            "beatGridPhase",
            "beatCount",
            "beats",
            "beatStrength",
            "downbeats",
            "meter",
            "onsets",
            "sections",
            "silence",
            "buildups",
            "drops",
            "energy",
            "spectrum",
            "stopAt",
            "finalWordBeatIndex",
        ):
            self.assertIn(key, self.bg)

        dur = self.bg["duration"]
        self.assertGreater(dur, 0)
        self.assertGreater(self.bg["sampleRate"], 0)
        self.assertTrue(60 <= self.bg["bpm"] <= 200.5)
        self.assertAlmostEqual(self.bg["beatInterval"], 60.0 / self.bg["bpm"], places=4)
        self.assertEqual(self.bg["meter"], 4)

    def test_beats_and_downbeats(self):
        dur = self.bg["duration"]
        beats = self.bg["beats"]
        strengths = self.bg["beatStrength"]
        downbeats = self.bg["downbeats"]

        self.assertEqual(self.bg["beatCount"], len(beats))
        self.assertEqual(len(strengths), len(beats))
        self.assertGreater(len(beats), 0)
        self.assertTrue(all(math.isfinite(b) and 0 <= b <= dur for b in beats))
        self.assertTrue(all(beats[i] < beats[i + 1] for i in range(len(beats) - 1)))
        self.assertTrue(all(math.isfinite(s) and 0 <= s <= 1.0 for s in strengths))

        self.assertGreater(len(downbeats), 0)
        self.assertTrue(all(downbeats[i] < downbeats[i + 1] for i in range(len(downbeats) - 1)))
        self.assertTrue(set(downbeats).issubset(set(beats)))

        idx = self.bg["finalWordBeatIndex"]
        self.assertTrue(0 <= idx < len(beats))
        self.assertAlmostEqual(beats[idx], self.bg["stopAt"], places=6)

    def test_onsets_sections_and_intervals(self):
        dur = self.bg["duration"]
        onsets = self.bg["onsets"]
        self.assertGreater(len(onsets), 0)
        for t, s in onsets:
            self.assertTrue(0 <= t <= dur)
            self.assertTrue(math.isfinite(s) and 0 <= s <= 1.0)
        self.assertTrue(all(onsets[i][0] <= onsets[i + 1][0] for i in range(len(onsets) - 1)))

        sections = self.bg["sections"]
        self.assertGreater(len(sections), 0)
        self.assertEqual(sections[0]["start"], 0.0)
        self.assertAlmostEqual(sections[-1]["end"], dur, places=3)
        for i, sec in enumerate(sections):
            self.assertLess(sec["start"], sec["end"])
            self.assertIn(sec["level"], (1, 2, 3, 4, 5))
            if i > 0:
                self.assertAlmostEqual(sec["start"], sections[i - 1]["end"], places=3)

        for key in ("silence", "buildups"):
            for a, b in self.bg[key]:
                self.assertTrue(0 <= a < b <= dur)

        drops = self.bg["drops"]
        self.assertTrue(all(0 <= d <= dur for d in drops))
        self.assertTrue(all(drops[i] < drops[i + 1] for i in range(len(drops) - 1)))

    def test_energy_and_spectrum_shapes(self):
        dur = self.bg["duration"]
        energy = self.bg["energy"]
        expected_energy_len = math.ceil(dur * energy["fps"])
        for curve in ("rms", "low", "mid", "high", "voc", "flux", "centroid", "drama"):
            arr = energy[curve]
            self.assertEqual(len(arr), expected_energy_len, msg=curve)
            self.assertTrue(all(math.isfinite(v) and 0.0 <= v <= 1.0 for v in arr), msg=curve)

        spec = self.bg["spectrum"]
        expected_spec_len = math.ceil(dur * spec["fps"])
        self.assertEqual(len(spec["data"]), spec["bands"])
        self.assertEqual(len(spec["edges"]), spec["bands"] + 1)
        self.assertTrue(all(spec["edges"][i] < spec["edges"][i + 1] for i in range(spec["bands"])))
        for band in spec["data"]:
            self.assertEqual(len(band), expected_spec_len)
            self.assertTrue(all(math.isfinite(v) and 0.0 <= v <= 1.0 for v in band))


class TestLyricsInvariants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bg = load_json(ROOT / "beatgrid.json")
        cls.ly = load_json(ROOT / "lyrics_en.json")

    def test_root_and_work_copies_match(self):
        self.assertEqual(
            (ROOT / "lyrics_en.json").read_bytes(),
            (HERE / "lyrics_en.json").read_bytes(),
        )

    def test_cue_schema_monotonic_and_bounds(self):
        lines = self.ly["lines"]
        self.assertEqual(self.ly["count"], len(lines))
        self.assertGreater(len(lines), 0)
        dur = self.bg["duration"]
        for i, cue in enumerate(lines):
            self.assertIn(cue["lang"], ("en", "mixed"))
            self.assertTrue(cue["text"].strip(), msg=f"empty cue at {i}")
            self.assertTrue(math.isfinite(cue["startTime"]))
            self.assertTrue(math.isfinite(cue["endTime"]))
            self.assertGreaterEqual(cue["startTime"], 0.0)
            self.assertGreater(cue["endTime"], cue["startTime"])
            self.assertLessEqual(cue["endTime"], dur)
            if i > 0:
                self.assertLessEqual(lines[i - 1]["startTime"], cue["startTime"])

        self.assertAlmostEqual(lines[-1]["startTime"], self.bg["stopAt"], places=6)

    def test_zero_cjk_in_lyrics_json(self):
        raw = read_text(ROOT / "lyrics_en.json")
        self.assertEqual(CJK_ALL_RE.findall(raw), [])

    def test_counting_cues_contiguous(self):
        slots = [c["slot"] for c in self.ly["lines"] if "slot" in c]
        self.assertEqual(slots, list(range(len(slots))))
        self.assertEqual(len(slots), 6)


class TestMathplanAndEventsInvariants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bg = load_json(ROOT / "beatgrid.json")
        cls.ly = load_json(ROOT / "lyrics_en.json")
        cls.plan = load_json(HERE / "mathplan.json")["figures"]
        cls.events = load_json(HERE / "events.json")

    def test_mathplan_cycles(self):
        self.assertEqual([f["g"] for f in self.plan], list(range(len(self.plan))))
        for f in self.plan:
            self.assertLess(f["t0"], f["t1"])
            self.assertLessEqual(f["t1"], f["t2"])
            self.assertLess(f["t2"], f["t3"])
            self.assertTrue(f["labels"])
            self.assertIn(f["p"], ("L", "R", "C"))

    def test_events_sorted_and_synced(self):
        dur = self.bg["duration"]
        self.assertGreater(len(self.events), 0)
        keys = [(e["s"], e.get("p", "")) for e in self.events]
        self.assertEqual(keys, sorted(keys))
        for e in self.events:
            self.assertGreaterEqual(e["s"], 0.0)
            self.assertGreater(e["d"], 0.0)
            self.assertLessEqual(e["s"], dur)
            self.assertIn(e["p"], ("L", "R", "C"))

        by_k = {e.get("k"): e for e in self.events if e.get("k")}
        for f in self.plan:
            self.assertIn(f["readout"], by_k)
            self.assertAlmostEqual(by_k[f["readout"]]["s"], f["t0"], places=3)

        count_cues = [c for c in self.ly["lines"] if "slot" in c]
        bigcounts = [e for e in self.events if e.get("kind") == "bigcount"]
        self.assertEqual(len(bigcounts), len(count_cues))
        for cue, ev in zip(count_cues, bigcounts):
            self.assertAlmostEqual(ev["s"], cue["startTime"], places=3)
            self.assertEqual(ev["slot"], cue["slot"])

        exec_stamps = [
            e for e in self.events if e.get("kind") == "bigstamp" and e.get("text") == "EXECUTION"
        ]
        self.assertEqual(len(exec_stamps), 1)
        self.assertAlmostEqual(exec_stamps[0]["s"], self.bg["stopAt"], places=3)


class TestBrowserAssetsAndGenerators(unittest.TestCase):
    def test_lyrics_js_matches_json(self):
        ly = load_json(ROOT / "lyrics_en.json")
        src = read_text(MV / "assets" / "lyrics.js")
        self.assertEqual(CJK_RE.findall(src), [])
        cues = json.loads(src[src.index("[") : src.rindex("]") + 1])
        self.assertEqual(len(cues), len(ly["lines"]))
        for js_cue, j_cue in zip(cues, ly["lines"]):
            self.assertAlmostEqual(js_cue["s"], j_cue["startTime"], places=3)
            self.assertAlmostEqual(js_cue["e"], j_cue["endTime"], places=3)
            self.assertEqual(js_cue["t"], j_cue["text"])
            self.assertIn(js_cue["m"], ("cold", "warm", "fault"))
            if "slot" in j_cue:
                self.assertEqual(js_cue.get("k"), j_cue["slot"])

    def test_beatgrid_js_matches_json(self):
        bg = load_json(ROOT / "beatgrid.json")
        src = read_text(MV / "assets" / "beatgrid.js")
        for key in ("bpm", "beatInterval", "beatGridPhase", "duration", "stopAt"):
            m = re.search(rf"\b{key}:\s*([0-9.]+)", src)
            self.assertIsNotNone(m, msg=key)
            self.assertAlmostEqual(float(m.group(1)), float(bg[key]), places=6, msg=key)
        expected_len = len(bg["energy"]["rms"])
        for curve in ("rms", "low", "mid", "high", "flux", "voc", "drama"):
            m = re.search(rf'"{curve}":\s*"([A-Za-z0-9+/=]+)"', src)
            self.assertIsNotNone(m, msg=curve)
            self.assertEqual(len(base64.b64decode(m.group(1))), expected_len, msg=curve)

    def test_generators_reproduce_committed_files_and_sync_math_idempotent(self):
        with tempfile.TemporaryDirectory() as td:
            tpath = pathlib.Path(td)
            (tpath / "work").mkdir()
            (tpath / "mv" / "compositions").mkdir(parents=True)
            (tpath / "mv" / "assets").mkdir(parents=True)
            for name in (
                "events.json",
                "mathplan.json",
                "build_events.mjs",
                "build_captions.mjs",
                "sync_math.py",
            ):
                shutil.copy2(HERE / name, tpath / "work" / name)
            shutil.copy2(MV / "assets" / "lyrics.js", tpath / "mv" / "assets" / "lyrics.js")
            for name in ("stage.html", "overlay.html", "events.html", "captions.html"):
                shutil.copy2(MV / "compositions" / name, tpath / "mv" / "compositions" / name)

            subprocess.run([sys.executable, "-B", str(tpath / "work" / "sync_math.py")], check=True)
            s1 = norm_nl(read_text(tpath / "mv" / "compositions" / "stage.html"))
            o1 = norm_nl(read_text(tpath / "mv" / "compositions" / "overlay.html"))
            e1 = norm_nl(read_text(tpath / "work" / "events.json"))

            subprocess.run([sys.executable, "-B", str(tpath / "work" / "sync_math.py")], check=True)
            self.assertEqual(s1, norm_nl(read_text(tpath / "mv" / "compositions" / "stage.html")))
            self.assertEqual(o1, norm_nl(read_text(tpath / "mv" / "compositions" / "overlay.html")))
            self.assertEqual(e1, norm_nl(read_text(tpath / "work" / "events.json")))

            self.assertEqual(s1, norm_nl(read_text(MV / "compositions" / "stage.html")))
            self.assertEqual(o1, norm_nl(read_text(MV / "compositions" / "overlay.html")))
            self.assertEqual(e1, norm_nl(read_text(HERE / "events.json")))

            subprocess.run(
                ["node", str(tpath / "work" / "build_events.mjs"), str(tpath / "mv")], check=True
            )
            self.assertEqual(
                norm_nl(read_text(tpath / "mv" / "compositions" / "events.html")),
                norm_nl(read_text(MV / "compositions" / "events.html")),
            )

            subprocess.run(
                ["node", str(tpath / "work" / "build_captions.mjs"), str(tpath / "mv")], check=True
            )
            self.assertEqual(
                norm_nl(read_text(tpath / "mv" / "compositions" / "captions.html")),
                norm_nl(read_text(MV / "compositions" / "captions.html")),
            )


class TestInlineScriptsAndShaderFixes(unittest.TestCase):
    def test_inline_scripts_parse_with_node(self):
        html_files = [MV / "index.html"] + sorted((MV / "compositions").glob("*.html"))
        with tempfile.TemporaryDirectory() as td:
            for html_path in html_files:
                src = read_text(html_path)
                scripts = [
                    m.group(1)
                    for m in re.finditer(r"<script\b[^>]*>([\s\S]*?)</script>", src)
                    if m.group(1).strip()
                ]
                self.assertGreater(len(scripts), 0, msg=html_path.name)
                for idx, code in enumerate(scripts):
                    js_file = pathlib.Path(td) / f"{html_path.stem}_{idx}.js"
                    js_file.write_text(code, encoding="utf-8")
                    res = subprocess.run(
                        ["node", "--check", str(js_file)], capture_output=True, text=True
                    )
                    self.assertEqual(
                        res.returncode,
                        0,
                        msg=f"{html_path.name} script#{idx}: {res.stderr}",
                    )

    def test_stage_vband_normalized_and_dynamic_spectrum_reads(self):
        stage = read_text(MV / "compositions" / "stage.html")
        self.assertIn("vBand = f;", stage)
        self.assertNotIn("vBand = aBand;", stage)
        self.assertIn("var sd = window.__HF_SPECTRUM || specData;", stage)

        overlay = read_text(MV / "compositions" / "overlay.html")
        self.assertIn("var specNow = window.__HF_SPECTRUM || SPEC;", overlay)

        events = read_text(MV / "compositions" / "events.html")
        self.assertIn("var specNow = window.__HF_SPECTRUM || spec;", events)


class TestPythonHelpersAndGates(unittest.TestCase):
    def test_parse_lyrics_helpers(self):
        m2 = parse_lyrics.TS.search("[01:02.34]")
        self.assertAlmostEqual(parse_lyrics.parse_time(m2), 62.34, places=3)
        m3 = parse_lyrics.TS.search("[00:05.125]")
        self.assertAlmostEqual(parse_lyrics.parse_time(m3), 5.125, places=3)
        m1 = parse_lyrics.TS.search("[02:00.5]")
        self.assertAlmostEqual(parse_lyrics.parse_time(m1), 120.5, places=3)
        m0 = parse_lyrics.TS.search("[00:10]")
        self.assertAlmostEqual(parse_lyrics.parse_time(m0), 10.0, places=3)

        cjk_word = chr(0x4E2D) + chr(0x6587)
        self.assertEqual(parse_lyrics.strip_cjk(f"{cjk_word} hello world"), "hello world")
        self.assertEqual(parse_lyrics.strip_cjk(f"foo{chr(0xFF1A)}bar"), "foobar")
        self.assertEqual(parse_lyrics.clean_latin("  a\u00a0  b  "), "a b")
        self.assertTrue(parse_lyrics.META.match("Lyrics: someone"))
        self.assertFalse(parse_lyrics.META.match("If I'm a sine wave"))

    def test_no_script_uses_os_before_import(self):
        for py_path in sorted(HERE.glob("*.py")):
            tree = ast.parse(read_text(py_path), filename=str(py_path))
            first_import_os = None
            for node in tree.body:
                if isinstance(node, ast.Import) and any(a.name == "os" for a in node.names):
                    first_import_os = node.lineno
                    break
                if isinstance(node, ast.ImportFrom) and node.module == "os":
                    first_import_os = node.lineno
                    break
            for node in tree.body:
                if isinstance(node, ast.Import) and any(a.name == "os" for a in node.names):
                    break
                if isinstance(node, ast.Assign):
                    names = [n.id for n in ast.walk(node.value) if isinstance(n, ast.Name)]
                    if "os" in names:
                        self.assertIsNotNone(first_import_os, msg=py_path.name)
                        self.assertGreater(node.lineno, first_import_os, msg=py_path.name)

    def test_audit_cjk_fails_when_cjk_present(self):
        clean = subprocess.run(
            [sys.executable, "-B", str(HERE / "audit_cjk.py")], capture_output=True, text=True
        )
        self.assertEqual(clean.returncode, 0, msg=clean.stdout + clean.stderr)

        with tempfile.TemporaryDirectory() as td:
            tpath = pathlib.Path(td)
            (tpath / "work").mkdir()
            (tpath / "mv" / "compositions").mkdir(parents=True)
            (tpath / "mv" / "assets").mkdir(parents=True)
            shutil.copy2(HERE / "audit_cjk.py", tpath / "work" / "audit_cjk.py")
            for rel in (
                "index.html",
                "compositions/stage.html",
                "compositions/captions.html",
                "compositions/events.html",
                "compositions/overlay.html",
                "assets/beatgrid.js",
                "assets/lyrics.js",
                "design.md",
            ):
                shutil.copy2(MV / rel, tpath / "mv" / rel)
            cap = tpath / "mv" / "compositions" / "captions.html"
            cap.write_text(read_text(cap) + f"\n<span>{chr(0x4E2D)}</span>\n", encoding="utf-8")

            dirty = subprocess.run(
                [sys.executable, "-B", str(tpath / "work" / "audit_cjk.py")],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(dirty.returncode, 0, msg="audit_cjk.py must fail on CJK hits")

    def test_mathstate_gate_fails_on_broken_plan(self):
        clean = subprocess.run(
            ["node", str(HERE / "test_mathstate.js")],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        self.assertEqual(clean.returncode, 0, msg=clean.stdout + clean.stderr)

        with tempfile.TemporaryDirectory() as td:
            tpath = pathlib.Path(td)
            (tpath / "work").mkdir()
            (tpath / "mv" / "compositions").mkdir(parents=True)
            shutil.copy2(HERE / "test_mathstate.js", tpath / "work" / "test_mathstate.js")
            shutil.copy2(HERE / "events.json", tpath / "work" / "events.json")
            shutil.copy2(HERE / "mathplan.json", tpath / "work" / "mathplan.json")
            shutil.copy2(MV / "compositions" / "stage.html", tpath / "mv" / "compositions" / "stage.html")
            shutil.copy2(MV / "compositions" / "overlay.html", tpath / "mv" / "compositions" / "overlay.html")

            plan = load_json(tpath / "work" / "mathplan.json")
            plan["figures"][0]["t0"] = 99.0
            (tpath / "work" / "mathplan.json").write_text(json.dumps(plan), encoding="utf-8")

            broken = subprocess.run(
                ["node", str(tpath / "work" / "test_mathstate.js")],
                cwd=str(tpath),
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(broken.returncode, 0, msg="test_mathstate.js must fail on broken plan")


if __name__ == "__main__":
    unittest.main(verbosity=2)
