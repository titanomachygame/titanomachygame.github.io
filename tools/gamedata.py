#!/usr/bin/env python3
"""Shared reader for the sync tools: takes single `const NAME = ...;` declarations out of the game source (read only)."""
import json
import re
import subprocess
from pathlib import Path

WIKI_DIR = Path(__file__).resolve().parent.parent
APP_DIR = WIKI_DIR.parent
SRC_JS = APP_DIR / "src" / "titanomachy.js"
BOONS_JS = APP_DIR / "src" / "boons.js"
IMG_DIRS = (APP_DIR / "www" / "img", APP_DIR / "src" / "img")
OUT_DATA = WIKI_DIR / "assets" / "data"
OUT_DATA.mkdir(parents=True, exist_ok=True)

JS = SRC_JS.read_text(encoding="utf-8")


def declaration(name: str) -> str:
    """The full `const NAME = ...;` text. Skips strings and comments, so an apostrophe in a comment is harmless."""
    m = re.search(rf"^  const {name}\s*=", JS, re.M)
    if not m:
        raise RuntimeError(f"Could not find const {name} in {SRC_JS}")
    j, depth, quote = m.end(), 0, None
    while j < len(JS):
        ch = JS[j]
        if quote:
            if ch == "\\":
                j += 1
            elif ch == quote:
                quote = None
        elif JS.startswith("//", j):
            j = JS.index("\n", j)
            continue
        elif JS.startswith("/*", j):
            j = JS.index("*/", j) + 2
            continue
        elif ch in "'\"`":
            quote = ch
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == ";" and depth == 0:
            return JS[m.start(): j + 1]
        j += 1
    raise RuntimeError(f"Unclosed declaration for {name}")


def load(names: list[str], result: str) -> dict:
    """Evaluates the named constants in Node, in the given order, and returns the JS expression `result`."""
    script = "\n".join(declaration(n) for n in names) + f"\nconsole.log(JSON.stringify({result}));"
    res = subprocess.run(["node", "-"], input=script, capture_output=True, text=True, encoding="utf-8")
    if res.returncode:
        raise RuntimeError(res.stderr)
    return json.loads(res.stdout)


def number(pattern: str) -> int:
    """One number that the game keeps inside a function instead of a constant."""
    m = re.search(pattern, JS)
    if not m:
        raise RuntimeError(f"Rule not found in the game source: {pattern}")
    return int(m.group(1))


def image(name: str) -> Path:
    name = Path(name).name
    for d in IMG_DIRS:
        if (d / name).exists():
            return d / name
    raise RuntimeError(f"Missing game image: {name}")


def thumb(src_name: str, dst: Path, size: int, quality: int = 80) -> str:
    """Writes a WebP copy if it is missing or older than the game's image. Returns the path the pages use."""
    from PIL import Image

    src = image(src_name)
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        im = Image.open(src)
        im.thumbnail((size, size), Image.Resampling.LANCZOS)
        im.save(dst, "WEBP", quality=quality, method=6)
    return dst.relative_to(WIKI_DIR).as_posix()


def write(name: str, payload: dict) -> None:
    (OUT_DATA / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
