"""Validate the actual downloadable trial, not only the source checkout."""
from pathlib import Path, PurePosixPath
import hashlib
import json
import unittest
import zipfile


ROOT = Path(__file__).resolve().parents[2]
PREVIEW = ROOT / "preview-build"


class PreviewBundleContract(unittest.TestCase):
    def setUp(self):
        archives = list(PREVIEW.glob("*-preview.zip"))
        self.assertEqual(len(archives), 1)
        self.archive = archives[0]
        with zipfile.ZipFile(self.archive) as archive:
            names = archive.namelist()
            self.assertEqual(len(names), len(set(names)))
            for name in names:
                parts = PurePosixPath(name)
                self.assertFalse(parts.is_absolute())
                self.assertNotIn("..", parts.parts)
                self.assertNotIn(".private", parts.parts)
            self.members = {name: archive.read(name) for name in names}

    def test_inner_and_outer_checksums_cover_exact_archive(self):
        outer = (PREVIEW / "SHA256SUMS").read_text().splitlines()
        self.assertIn(
            f"{hashlib.sha256(self.archive.read_bytes()).hexdigest()}  {self.archive.name}",
            outer,
        )
        checks = dict(
            (name, digest)
            for digest, name in (
                line.split("  ", 1)
                for line in self.members["SHA256SUMS"].decode().splitlines()
            )
        )
        self.assertEqual(set(checks), set(self.members) - {"SHA256SUMS"})
        for name, digest in checks.items():
            with self.subTest(name=name):
                self.assertEqual(hashlib.sha256(self.members[name]).hexdigest(), digest)

    def test_shipped_audio_metadata_meets_ha_contract(self):
        prefix = "custom_components/loxone/"
        manifest = json.loads(self.members[prefix + "manifest.json"])
        declared = set(manifest.get("dependencies", [])) | set(
            manifest.get("after_dependencies", [])
        )
        self.assertLessEqual({"http", "lovelace"}, declared)
        for filename in ("strings.json", "translations/en.json"):
            services = json.loads(self.members[prefix + filename])["services"]
            for name, service in services.items():
                if name.startswith("audio_") and "description" in service:
                    with self.subTest(filename=filename, service=name):
                        text = service["description"]
                        self.assertEqual(text, text.strip())

    def test_version_and_bundled_wheel_identity(self):
        versions = json.loads(self.members["VERSIONS.json"])
        manifest = json.loads(self.members["custom_components/loxone/manifest.json"])
        self.assertEqual(manifest["version"], versions["audio_adapter"])
        for filename, digest in versions["wheels"].items():
            self.assertEqual(
                hashlib.sha256(self.members["custom_components/loxone/_wheels/" + filename]).hexdigest(),
                digest,
            )
        for requirement in manifest["requirements"]:
            self.assertNotIn(" ", requirement)
            self.assertIn("@file:///config/custom_components/loxone/_wheels/", requirement)
            filename, digest = requirement.rsplit("/", 1)[1].split("#sha256=", 1)
            self.assertEqual(versions["wheels"][filename], digest)


if __name__ == "__main__":
    unittest.main()
