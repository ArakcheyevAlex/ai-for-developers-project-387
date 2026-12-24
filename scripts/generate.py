import argparse
import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def generate(output: Path) -> None:
    subprocess.run(
        ["node_modules/.bin/tsp", "compile", ".", "--output-dir", str(output)],
        check=True,
    )
    sdk = output / "sdk"
    subprocess.run(
        [
            "openapi-python-client",
            "generate",
            "--config",
            "sdk-config.yaml",
            "--path",
            str(output / "openapi.json"),
            "--meta",
            "none",
            "--output-path",
            str(sdk),
            "--overwrite",
            "--fail-on-warning",
        ],
        check=True,
    )
    # Генератор может ссылаться на соседний модуль через родительский пакет.
    for path in sdk.rglob("*.py"):

        def normalize(match: re.Match[str], source: Path = path) -> str:
            package = source.parents[len(match[1]) - 1].relative_to(output)
            module = package.joinpath(*match[2].split("."))
            current = source.parent.relative_to(output)
            if module.is_relative_to(current):
                return "from ." + ".".join(module.relative_to(current).parts)
            return "from generated." + ".".join(module.parts)

        path.write_text(re.sub(r"\bfrom (\.\.+)([\w.]*)", normalize, path.read_text()))


def files(root: Path) -> dict[Path, bytes]:
    return {
        p.relative_to(root): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }


parser = argparse.ArgumentParser()
parser.add_argument("--check", action="store_true")
target = Path("generated")
check = parser.parse_args().check
with TemporaryDirectory() as directory:
    fresh = Path(directory)
    generate(fresh)
    if check:
        expected = files(fresh)
        actual = files(target)
        changed = {
            p
            for p in actual.keys() | expected.keys()
            if actual.get(p) != expected.get(p)
        }
        if changed:
            raise SystemExit("Повторите task generate: " + ", ".join(map(str, changed)))
    else:
        target.mkdir(exist_ok=True)
        if (target / "sdk").exists():
            shutil.rmtree(target / "sdk")
        shutil.copytree(fresh, target, dirs_exist_ok=True)
