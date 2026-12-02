"""Run the mock demonstrations as a test: python3 -m unittest tests.test_gudi"""
import unittest


class MockScenarios(unittest.TestCase):
    def test_all_scenarios(self):
        from gudi.demo import main

        self.assertEqual(main(), 0)


class ShotListsAndMedia(unittest.TestCase):
    def test_shot_lists_build_and_validate(self):
        import subprocess, sys
        r = subprocess.run([sys.executable, "scripts/plan/shotlists.py"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_payloads_resolve_to_media_ids(self):
        import io, json, contextlib
        from gudi.payload_test import main as pt
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            pt()
        d = json.loads(buf.getvalue())
        still, clip, ext = d["payloads"]
        self.assertEqual(still["held"], [])
        self.assertEqual([m["role"] for m in still["params"]["medias"]], ["image_references", "image_references"])
        self.assertEqual(clip["params"]["medias"][0]["role"], "start_image")
        self.assertTrue(ext["held"])  # identified exterior without a photo is held


class GateA(unittest.TestCase):
    """No paid call before the creative brief is approved (docs/CREATIVE-BRIEF.md). Zero spend."""

    def test_brief_gate(self):
        import json, tempfile
        from pathlib import Path
        from gudi import brief
        from gudi.episodes import Episode

        root = Path(tempfile.mkdtemp(prefix="gudi-gate-"))
        d = root / "ep-test"
        d.mkdir()
        (d / "episode.json").write_text(json.dumps({"id": "ep-test"}))
        (d / "voice.te.txt").write_text("పరీక్ష\n", encoding="utf-8")
        (d / "reference-board.json").write_text(json.dumps({"references": []}))
        (d / "shots.json").write_text(json.dumps({"revision": 1, "shots": []}))
        ep = lambda: Episode("ep-test", root=root)

        self.assertIn("creative brief missing", ep().approval_problems()[0])
        brief.new(d, "Test")
        self.assertIn("not approved", ep().approval_problems()[0])
        block, _ = brief.check(d)
        self.assertTrue(any("scorecard" in b for b in block))
        self.assertTrue(any("opening-mockup" in b for b in block))
        with self.assertRaises(SystemExit):
            brief.approve(d, "tester", "A")  # incomplete brief cannot be approved

        t = (d / "brief.md").read_text(encoding="utf-8")
        for c, s in (("Audience interest", 4), ("Cultural familiarity", 4), ("Curiosity", 4), ("Shareability", 3)):
            t = t.replace(f"| {c} | 0 |", f"| {c} | {s} |")
        t = t.replace("- [ ] Every claim", "- [x] Every claim").replace("- [ ] Sacred images", "- [x] Sacred images")
        t = t.replace("Recommended: <A, B or C>, because", "Recommended: B, because it states the stakes")
        (d / "brief.md").write_text(t, encoding="utf-8")
        (d / "opening-mockup" / "frame1.png").write_bytes(b"mock")
        self.assertEqual(brief.check(d)[0], [])
        rec = brief.approve(d, "tester", "B")
        self.assertEqual(rec["topic_total"], 15)
        self.assertEqual(brief.problems(d), [])
        self.assertEqual(ep().approval_problems(), ["script, visual approach and caps not approved"])

        (d / "opening-mockup" / "frame1.png").write_bytes(b"changed")
        self.assertIn("changed since Gate A", ep().approval_problems()[0])
        (d / "opening-mockup" / "frame1.png").write_bytes(b"mock")
        self.assertEqual(brief.problems(d), [])
        (d / "brief.md").write_text(t + "\nedit\n", encoding="utf-8")
        self.assertIn("changed since Gate A", ep().approval_problems()[0])

        (d / "episode.json").write_text(json.dumps({"id": "ep-test", "brief_gate": "pre-gate"}))
        self.assertEqual(brief.problems(d), [])  # episodes made before 2 Dec 2026


# The full seven-film rehearsal with renders takes ~25 min: python3 -m gudi.batch_demo


if __name__ == "__main__":
    unittest.main()
