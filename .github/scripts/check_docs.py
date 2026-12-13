"""Checks the guides of the repository it is started in. Run by .github/workflows/checks.yml.

  check_docs.py links         every link to a file here, or to a file or folder in a Lupa repository, leads somewhere
  check_docs.py manifests DIR writes the Kubernetes manifests found in the guides to DIR, one file for each"""
import os, re, subprocess, sys, urllib.error, urllib.request
from pathlib import Path

ROOT = Path.cwd()
GUIDES = [ROOT / name for name in subprocess.check_output(["git", "ls-files", "*.md"], text=True).splitlines()]


def links():
    bad, asked = [], {}
    for guide in GUIDES:
        text = re.sub(r"(?s)```.*?```", "", guide.read_text())
        for link in re.findall(r"\]\(([^)\s]+)\)|(?:href|src)=\"([^\"]+)\"", text):
            link = (link[0] or link[1]).split("#")[0]
            if not link:
                continue
            if re.match(r"https://github\.com/uselupa/[\w.-]+/(tree|blob)/", link):
                if link not in asked:
                    try:
                        urllib.request.urlopen(urllib.request.Request(link, method="HEAD"), timeout=30).close()
                        asked[link] = True
                    except urllib.error.HTTPError as problem:
                        asked[link] = problem.code != 404
                    except OSError:
                        asked[link] = True  # the network, not the guide
                found = asked[link]
            elif re.match(r"[a-z]+:", link):
                continue
            else:
                found = (guide.parent / link).exists()
            if not found:
                bad.append(f"::error file={guide.relative_to(ROOT)}::This link leads nowhere: {link}")
    print("\n".join(bad) or f"OK: the links in {len(GUIDES)} files")
    return 1 if bad else 0


def manifests(folder):
    os.makedirs(folder, exist_ok=True)
    count = 0
    for guide in GUIDES:
        for block in re.findall(r"(?ms)^```ya?ml\n(.*?)^```", guide.read_text()):
            if re.search(r"(?m)^apiVersion:", block):
                count += 1
                (Path(folder) / f"{guide.stem}-{count}.yaml").write_text(block)
    print(f"{count} manifests")
    return 0


if __name__ == "__main__":
    sys.exit(links() if sys.argv[1] == "links" else manifests(sys.argv[2]))
