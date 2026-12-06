"""Regression test: the Python project must build from its own sdist."""

import email
import pathlib
import subprocess
import tarfile
import tempfile
import unittest
import zipfile


class DistributionTest(unittest.TestCase):
    def test_sdist_and_wheel_include_readme_and_cli(self):
        project = pathlib.Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as output:
            result = subprocess.run(
                ["uv", "build", "--out-dir", output],
                cwd=project,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            expected_readme = (project / "README.md").read_text(encoding="utf-8")
            self.assertIn("https://github.com/lucavb/lepro-local#readme", expected_readme)
            sdist, = pathlib.Path(output).glob("*.tar.gz")
            wheel, = pathlib.Path(output).glob("*.whl")
            with tarfile.open(sdist) as archive:
                names = archive.getnames()
                self.assertTrue(any(name.endswith("/README.md") for name in names))
                self.assertFalse(any(".." in pathlib.PurePosixPath(name).parts for name in names))
            with zipfile.ZipFile(wheel) as archive:
                metadata_name, = (name for name in archive.namelist() if name.endswith(".dist-info/METADATA"))
                metadata = email.message_from_bytes(archive.read(metadata_name))
                payload = metadata.get_payload(decode=True)
                self.assertIsInstance(payload, bytes)
                assert isinstance(payload, bytes)
                self.assertEqual(payload.decode("utf-8").strip(), expected_readme.strip())
                entries_name, = (name for name in archive.namelist() if name.endswith(".dist-info/entry_points.txt"))
                self.assertIn("lepro-ctl = lepro.cli.ctl:main", archive.read(entries_name).decode())
