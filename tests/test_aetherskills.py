import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AETHERCUT = ROOT / "skills" / "aether-cut" / "scripts" / "aethercut.py"
DESIGN_AUDIT = ROOT / "skills" / "aether-design" / "scripts" / "design_audit.py"
REPO_AUDIT = ROOT / "skills" / "aether-ship" / "scripts" / "repo_audit.py"


class TestAetherSkills(unittest.TestCase):
    def test_skill_frontmatter_valid(self) -> None:
        skills_dir = ROOT / "skills"
        skill_files = list(skills_dir.glob("*/SKILL.md"))
        self.assertGreaterEqual(len(skill_files), 3)
        for sf in skill_files:
            content = sf.read_text(encoding="utf-8")
            self.assertTrue(content.startswith("---\n"), f"{sf} missing YAML frontmatter")
            fm_match = re.search(r"^---\n(.*?)\n---", content, re.DOTALL)
            self.assertIsNotNone(fm_match, f"{sf} invalid frontmatter block")
            fm = fm_match.group(1)
            self.assertIn("name:", fm)
            self.assertIn("description:", fm)

    def test_design_audit_contrast_and_slop_detection(self) -> None:
        # High contrast obsidian monochrome pair passes WCAG AA/AAA
        proc = subprocess.run(
            [sys.executable, str(DESIGN_AUDIT), "contrast", "#FAFAFA", "#09090B"],
            capture_output=True,
            text=True,
            check=True,
        )
        res = json.loads(proc.stdout)
        self.assertTrue(res["wcag_aa_normal"])
        self.assertGreater(res["ratio"], 15.0)

        # Bad AI-slop CSS gets flagged; clean token CSS scores Grade A
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.css"
            bad.write_text(
                ".hero { background: linear-gradient(90deg, #7c3aed, #6366f1); border-radius: 32px; outline: none; }\n",
                encoding="utf-8",
            )
            p_bad = subprocess.run(
                [sys.executable, str(DESIGN_AUDIT), "audit", str(bad), "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            bad_report = json.loads(p_bad.stdout)
            self.assertLess(bad_report["score"], 80)
            rules = {f["rule"] for f in bad_report["findings"]}
            self.assertIn("purple-indigo-gradient", rules)
            self.assertIn("over-rounded-card", rules)

        tokens_css = ROOT / "skills" / "aether-design" / "references" / "design-tokens.css"
        p_good = subprocess.run(
            [sys.executable, str(DESIGN_AUDIT), "audit", str(tokens_css), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        good_report = json.loads(p_good.stdout)
        self.assertEqual(good_report["score"], 100)

    def test_repo_audit_self_check(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(REPO_AUDIT), str(ROOT), "--json"],
            capture_output=True,
            text=True,
        )
        report = json.loads(proc.stdout)
        self.assertGreaterEqual(report["score"], 85, f"Self-audit failed: {report}")
        self.assertTrue(report["ready_to_launch"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg not installed")
    def test_aethercut_end_to_end_pipeline(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "src.mp4"
            short_out = tmp_path / "short.mp4"
            cap_out = tmp_path / "captioned.mp4"
            gif_out = tmp_path / "demo.gif"
            cs_out = tmp_path / "sheet.png"
            srt = tmp_path / "subs.srt"

            # Synthesize a 2-second 1280x720 test clip with audible sine tone at -14 LUFS
            subprocess.run(
                [
                    "ffmpeg",
                    "-y",
                    "-f",
                    "lavfi",
                    "-i",
                    "testsrc2=size=1280x720:rate=30:duration=2",
                    "-f",
                    "lavfi",
                    "-i",
                    "sine=frequency=440:duration=2",
                    "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=7",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:a",
                    "aac",
                    str(src),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            # 1. Probe
            p_probe = subprocess.run(
                [sys.executable, str(AETHERCUT), "probe", str(src)],
                capture_output=True,
                text=True,
                check=True,
            )
            probe_data = json.loads(p_probe.stdout)
            self.assertEqual(probe_data["video"]["width"], 1280)
            self.assertEqual(probe_data["video"]["height"], 720)

            # 2. Shorts 9:16 blur reframe
            subprocess.run(
                [sys.executable, str(AETHERCUT), "shorts", str(src), str(short_out), "--mode", "blur"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertTrue(short_out.exists())

            # 3. Burn word-highlighted captions
            srt.write_text("1\n00:00:00,100 --> 00:00:01,800\nBuild faster with AetherCut\n", encoding="utf-8")
            subprocess.run(
                [sys.executable, str(AETHERCUT), "captions", str(short_out), str(srt), str(cap_out)],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertTrue(cap_out.exists())

            # 4. GIF export
            subprocess.run(
                [sys.executable, str(AETHERCUT), "gif", str(src), str(gif_out), "--width", "480", "--fps", "10"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertTrue(gif_out.exists())

            # 5. QA check + contact sheet
            p_qa = subprocess.run(
                [sys.executable, str(AETHERCUT), "qa", str(cap_out), "--contact-sheet", str(cs_out)],
                capture_output=True,
                text=True,
                check=True,
            )
            qa_data = json.loads(p_qa.stdout)
            self.assertEqual(qa_data["media"]["video"]["width"], 1080)
            self.assertEqual(qa_data["media"]["video"]["height"], 1920)
            self.assertTrue(cs_out.exists())


if __name__ == "__main__":
    unittest.main()
