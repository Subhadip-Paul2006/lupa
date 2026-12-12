"""Point the tap at a published release, using its downloaded agent archive."""
import hashlib
from pathlib import Path
import re
import sys


def update(formula, tag, archive):
    if not re.fullmatch(r"v\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?", tag):
        raise ValueError(f"Invalid release tag: {tag}")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    text = formula.read_text(encoding="utf-8")
    for key, value in (
        ("url", f"https://github.com/uselupa/lupa/releases/download/{tag}/lupa-agent.zip"),
        ("version", tag[1:]),
        ("sha256", digest),
    ):
        text, count = re.subn(rf'^  {key} "[^"]+"$', f'  {key} "{value}"', text, flags=re.M)
        if count != 1:
            raise ValueError(f"Expected exactly one {key} in {formula}")
    formula.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    update(Path(__file__).resolve().parents[1] / "Formula/lupa.rb", sys.argv[1], Path(sys.argv[2]))
