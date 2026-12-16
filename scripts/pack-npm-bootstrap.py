"""Build working CR102 preview packages locally without staging or publishing."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = "0.0.0-bootstrap.0"
NAMES = ("lastro", "cava-json", "bitola")


def build(name, work):
    folder = ROOT / name
    meta = json.loads((folder / "package.json").read_text())
    if meta["name"] != f"@raikeep/{name}" or meta["repository"]["url"] != f"git+https://github.com/Burkhardt/{name}.git":
        raise ValueError(f"Unexpected package identity for {name}")
    release = meta["version"]
    meta["version"] = PREVIEW
    if name != "lastro":
        meta["dependencies"]["@raikeep/lastro"] = PREVIEW

    # Compile private copies so CLI versions and dependencies agree without
    # changing the release sources or reusing stale output from dist.
    pkg = work / name
    shutil.copytree(folder / "src", pkg / "src")
    for file in ("LICENSE", "tsconfig.json"):
        shutil.copyfile(folder / file, pkg / file)
    (pkg / "package.json").write_text(json.dumps(meta, indent=2) + "\n")
    if meta.get("bin"):
        (pkg / "src/version.ts").write_text(f'export const version = "{PREVIEW}";\n')
    readme = (folder / "README.md").read_text().replace(f"@{release}", f"@{PREVIEW}")
    lines = []
    for line in readme.splitlines():
        if line.startswith("# "):
            line += "\n\n**Experimental preview. Use disposable local data only.**"
        lines.append(line)
    (pkg / "README.md").write_text("\n".join(lines) + "\n")

    modules = folder / "node_modules"
    for dep in meta["devDependencies"].keys() | meta["dependencies"].keys():
        source = work / "lastro" if dep == "@raikeep/lastro" else modules / dep
        if not source.is_dir():
            raise FileNotFoundError(f"Install dependencies for {name} first. Missing {source}")
        link = pkg / "node_modules" / dep
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(source, target_is_directory=True)
    subprocess.run(["node", modules / "typescript/bin/tsc", "-p", "tsconfig.json"], cwd=pkg, check=True)
    subprocess.run(["npm", "pack", "--offline", "--ignore-scripts", "--pack-destination", work],
                   cwd=pkg, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.glob("*.tgz")):
        parser.error("Use a fresh output directory to avoid mixing old and new archives.")
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        for name in NAMES:
            build(name, work)
        for archive in work.glob("*.tgz"):
            shutil.copyfile(archive, output / archive.name)


if __name__ == "__main__":
    main()
