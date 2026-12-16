"""Check local release wiring without invoking a registry or GitHub."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

root = Path(__file__).resolve().parents[2]
manifest = json.loads((root / "scripts/release-manifest.json").read_text())
version = manifest["current_version"]
packages = {row["name"]: row for row in manifest["packages"]}
assert len(packages) == len(manifest["packages"]) == 16
assert all(packages[k]["dependencies"] == ["lastro"] for k in ("bitola","cava-json"))
for name in ("lastro", "cava-json", "bitola"):
    scoped = f"@raikeep/{name}"
    package = packages[name]
    assert package["type"] == "npm" and package["packageId"] == scoped
    folder = root / name
    meta = json.loads((root / package["packageJson"]).read_text())
    assert meta["name"] == scoped and meta["version"] == version
    assert all(meta[k] for k in ("description", "keywords", "homepage", "bugs", "license", "engines"))
    assert meta["repository"]["url"] == f"git+https://github.com/Burkhardt/{name}.git"
    if name != "lastro":
        assert meta["dependencies"]["@raikeep/lastro"] == version
    workflow = (folder / ".github/workflows" / package["workflow"]).read_text()
    assert "id-token: write" in workflow and "npm publish" in workflow and "NPM_TOKEN" not in workflow
    readme = (folder / "README.md").read_text()
    assert f"npm install {scoped}" in readme and f"npmjs.com/package/{scoped}" in readme
    assert f'"Burkhardt/{name}"' in workflow and f'"{scoped}"' in workflow
    if name != "lastro":
        assert list(meta["bin"]) == [name.removesuffix("-json")]
    badge = name.removesuffix("-json")
    for color in ("dark", "red", "light"):
        asset = f"assets/{badge}-badge-{color}.svg"
        assert (folder / asset).is_file()
        if color != "light":
            assert f"https://raw.githubusercontent.com/Burkhardt/{name}/main/{asset}" in readme
    for target in manifest["targets"]:
        if target["path"].startswith(name + "/"):
            content = (root / target["path"]).read_text()
            for rule in target["replacements"]:
                matches = re.findall(rule["pattern"], content)
                assert matches and set(matches) == {version}, (target["path"], matches)
    print(name, version, "release wiring passed")

# Inspect what npm would receive, including its flattened archive filenames.
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp)
    subprocess.run([sys.executable, root / "scripts/pack-npm-bootstrap.py", out], check=True)
    for name in ("lastro", "cava-json", "bitola"):
        archive = out / f"raikeep-{name}-0.0.0-bootstrap.0.tgz"
        with tarfile.open(archive) as tar:
            files = set(tar.getnames())
            assert {"package/LICENSE", "package/README.md", "package/package.json",
                    "package/dist/index.js", "package/dist/index.d.ts"} <= files
            assert all("/node_modules/" not in f for f in files)
            meta = json.load(tar.extractfile("package/package.json"))
            assert meta["name"] == packages[name]["packageId"]
            assert meta["version"] == "0.0.0-bootstrap.0"
            assert meta["repository"]["url"] == f"git+https://github.com/Burkhardt/{name}.git"
            for entry in (*meta["exports"].values(), *meta.get("bin", {}).values()):
                assert "package/" + entry.removeprefix("./") in files
            if name != "lastro":
                assert meta["dependencies"]["@raikeep/lastro"] == meta["version"]
            if "bin" in meta:
                assert meta["version"] in tar.extractfile("package/dist/version.js").read().decode()
    print("Three working scoped preview archives passed")
