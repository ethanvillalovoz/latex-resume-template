import subprocess
import sys
import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from release import prepare


ROOT = Path(__file__).resolve().parents[1]


class StarterZipTests(unittest.TestCase):
    def test_prepare_builds_deterministic_standalone_starters(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = root / "dist"
            check = root / "release-check"
            prepare(output, check)

            starters = {
                "resume": ("src/starter-resume.tex", {"LICENSE", "THIRD_PARTY_NOTICES.md"}),
                "cv": ("src/cv/starter-cv.tex", {"LICENSE", "THIRD_PARTY_NOTICES.md", "res.cls"}),
            }
            first_build = {}
            for name, (source, supporting_files) in starters.items():
                with self.subTest(template=name):
                    archive = output / f"{name}-template.zip"
                    first_build[name] = archive.read_bytes()
                    with ZipFile(archive) as bundle:
                        self.assertCountEqual(
                            bundle.namelist(), {"main.tex", *supporting_files}
                        )
                        self.assertEqual(
                            bundle.read("main.tex"), (ROOT / source).read_bytes()
                        )
                        for member in bundle.namelist():
                            self.assertEqual(
                                (check / name / member).read_bytes(), bundle.read(member)
                            )
                        if name == "cv":
                            self.assertEqual(
                                bundle.read("res.cls"), (ROOT / "src/cv/res.cls").read_bytes()
                            )
                    (check / name / "main.pdf").write_bytes(b"stale output")

            prepare(output, check)
            for name, first_bytes in first_build.items():
                self.assertEqual(
                    (output / f"{name}-template.zip").read_bytes(), first_bytes
                )
                self.assertFalse((check / name / "main.pdf").exists())


class ReleaseVerificationTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.manifest = self.directory / "SHA256SUMS"

        entries = []
        for name in (
            "resume-example.pdf",
            "cv-example.pdf",
            "resume-starter.pdf",
            "cv-starter.pdf",
            "resume-template.zip",
            "cv-template.zip",
        ):
            data = name.encode("ascii")
            (self.directory / name).write_bytes(data)
            entries.append(f"{sha256(data).hexdigest()}  {name}\n")
        self.manifest.write_text("".join(entries), encoding="ascii")

    def verify_directory(self):
        return subprocess.run(
            [sys.executable, "-S", ROOT / "scripts/release.py", "verify", self.directory],
            capture_output=True,
            check=False,
            text=True,
        )

    def test_accepts_complete_release(self):
        result = self.verify_directory()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_rejects_tampered_asset(self):
        (self.directory / "cv-template.zip").write_bytes(b"tampered")
        result = self.verify_directory()
        self.assertEqual(result.returncode, 1)
        self.assertIn("checksum mismatch for cv-template.zip", result.stderr)

    def test_rejects_missing_asset(self):
        (self.directory / "resume-example.pdf").unlink()
        result = self.verify_directory()
        self.assertEqual(result.returncode, 1)
        self.assertIn("resume-example.pdf", result.stderr)

    def test_rejects_unexpected_asset(self):
        (self.directory / "extra.zip").touch()
        result = self.verify_directory()
        self.assertEqual(result.returncode, 1)
        self.assertIn("extra.zip", result.stderr)

    def test_rejects_symlink_for_expected_asset(self):
        (self.directory / "cv-example.pdf").unlink()
        (self.directory / "cv-example.pdf").symlink_to("resume-example.pdf")
        result = self.verify_directory()
        self.assertEqual(result.returncode, 1)
        self.assertIn("expected a regular file", result.stderr)

    def test_rejects_duplicate_missing_and_unexpected_checksum_entries(self):
        entries = self.manifest.read_text(encoding="ascii").splitlines()
        unexpected = entries[0].replace("resume-example.pdf", "../resume-example.pdf")
        for problem, replacement in {
            "duplicate": entries + entries[:1],
            "missing": entries[1:],
            "unexpected": [unexpected, *entries[1:]],
        }.items():
            with self.subTest(problem=problem):
                self.manifest.write_text("\n".join(replacement) + "\n", encoding="ascii")
                result = self.verify_directory()
                self.assertEqual(result.returncode, 1)
                self.assertIn(problem, result.stderr)


if __name__ == "__main__":
    unittest.main()
