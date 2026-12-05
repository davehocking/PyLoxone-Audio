"""Exercise HA's native installer on the exact extracted trial wheels, offline imports."""
from pathlib import Path
import hashlib
import importlib
import importlib.metadata as metadata
import json
import os
import sys
import zipfile


def main():
    preview, target = map(lambda value: Path(value).resolve(), sys.argv[1:])
    versions = json.loads((preview / "VERSIONS.json").read_text())
    manifest = json.loads((preview / "custom_components/loxone/manifest.json").read_text())
    if metadata.version("homeassistant") != versions["home_assistant_test_target"]:
        raise RuntimeError("Wrong native HA interpreter")
    os.environ.update(UV_PYTHON=sys.executable, UV_PYTHON_DOWNLOADS="never", UV_INDEX_URL="https://pypi.org/simple")
    from homeassistant.util import package
    import homeassistant
    constraints = Path(homeassistant.__file__).parent / "package_constraints.txt"
    if versions.get("dependency_mode") == "public-pins":
        expected = ["pyloxone-api==0.6.1", "PyLoxone-Audio==0.2.1"]
        if manifest["requirements"] != expected or versions["requirements"] != expected:
            raise RuntimeError("Unexpected public dependency pins")
        provenance = json.loads((preview / "PROVENANCE.json").read_text())
        for name, expected_hash in provenance["shipping_files"].items():
            member = Path(name)
            if member.is_absolute() or any(part in {"..", ".private"} for part in member.parts) or "\\" in name or not (preview / member).resolve().is_relative_to(preview):
                raise RuntimeError("Unsafe preview source member")
            if hashlib.sha256((preview / member).read_bytes()).hexdigest() != expected_hash:
                raise RuntimeError("Preview source member mismatch")
        if list((preview / "custom_components/loxone").glob("_wheels/*")):
            raise RuntimeError("Public-pin preview must not bundle private wheels")
        if target.exists():
            raise RuntimeError("Use a fresh isolated dependency target")
        # Core12 removed install_package(target=...). Keep the native installer,
        # but direct uv to a NEW venv instead of modifying the caller's runtime.
        import venv
        venv.EnvBuilder(with_pip=False).create(target)
        os.environ["UV_PYTHON"] = str(target / "bin/python")
        for requirement in expected:
            if not package.install_package(requirement, constraints=str(constraints), timeout=180):
                raise RuntimeError("Native public-pin installation failed")
        site_root = target / "lib" / f"python{sys.version_info.major}.{sys.version_info.minor}" / "site-packages"
        sys.path.insert(0, str(site_root))
        importlib.invalidate_caches()
        import pyloxone_api
        import pyloxone_audio
        for module, distribution, version in [(pyloxone_api, "pyloxone-api", "0.6.1"), (pyloxone_audio, "PyLoxone-Audio", "0.2.1")]:
            if not Path(module.__file__).resolve().is_relative_to(target) or metadata.version(distribution) != version:
                raise RuntimeError("Wrong installed dependency origin/version")
        if pyloxone_api.__version__ != "0.6.1":
            raise RuntimeError("Wrong API code version")
        print(json.dumps({"native_ha": metadata.version("homeassistant"), "api": metadata.version("pyloxone-api"), "audio": metadata.version("PyLoxone-Audio"), "public_pins": expected, "target": str(target), "source_members_verified": len(provenance["shipping_files"]), "imports_from_fresh_target": True}))
        return
    requirements = []
    for shipped in manifest["requirements"]:
        if "@file:///config/custom_components/loxone/_wheels/" not in shipped:
            raise RuntimeError("Preview requirements must identify the bundled, hash-pinned wheels")
        effective = shipped.replace("file:///config/", "file://" + str(preview) + "/")
        if not package.install_package(effective, target=str(target), constraints=str(constraints), timeout=120):
            raise RuntimeError("Native installation failed")
        requirements.append(effective)
    bad = requirements[0].split("#sha256=", 1)[0] + "#sha256=" + "0" * 64
    if package.install_package(bad, target=str(target.parent / "wrong-hash"), constraints=str(constraints), timeout=120):
        raise RuntimeError("Wrong-hash wheel was not rejected")
    sys.path.insert(0, str(target))
    importlib.invalidate_caches()
    import pyloxone_api
    import pyloxone_audio
    for module in [pyloxone_api, pyloxone_audio]:
        if not Path(module.__file__).resolve().is_relative_to(target):
            raise RuntimeError("Import did not use the freshly installed preview")
    if metadata.version("pyloxone-api") != versions["api_private_build"] or pyloxone_api.__version__ != versions["api_private_build"]:
        raise RuntimeError("API package/code identity mismatch")
    if metadata.version("PyLoxone-Audio") != versions["audio_library"]:
        raise RuntimeError("Audio package identity mismatch")
    for wheel in (preview / "custom_components/loxone/_wheels").glob("*.whl"):
        if hashlib.sha256(wheel.read_bytes()).hexdigest() != versions["wheels"][wheel.name]:
            raise RuntimeError("Bundled wheel identity mismatch")
        with zipfile.ZipFile(wheel) as archive:
            for name in archive.namelist():
                if name.startswith(("pyloxone_api/", "pyloxone_audio/")) and not name.endswith("/"):
                    if hashlib.sha256((target / name).read_bytes()).digest() != hashlib.sha256(archive.read(name)).digest():
                        raise RuntimeError("Installed runtime differs from the shipped wheel")
    print(json.dumps({"native_ha": metadata.version("homeassistant"), "api": metadata.version("pyloxone-api"), "audio": metadata.version("PyLoxone-Audio"), "wrong_hash_rejected": True, "installed_runtime_matches_wheels": True}))


if __name__ == "__main__":
    main()
