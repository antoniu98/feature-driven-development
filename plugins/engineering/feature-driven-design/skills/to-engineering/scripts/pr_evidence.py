#!/usr/bin/env python3
"""Visual proof for the pull request of one FDD feature. Stdlib only.

  pr_evidence.py --feature DIR --base REF [--repo DIR]

When the diff against --base changes UI files, the feature's evidence/ folder must hold
evidence.md, at least one screenshot and one recording, all committed. evidence.md lists
every media file in a numbered `Walk order:` list (file names in backticks) and ends the
list with a `Not shown:` line. Prints the `## Visual proof` block for the PR body, with
the media after the list in walk order, and exits 0, or lists what is wrong on stderr and
exits 1. With no UI change it prints a line saying so.

Media links point at the HEAD commit on GitHub, so they still resolve after the branch
is deleted. GitHub has no API to attach files to a PR, so the files ride in the branch.
"""
import argparse, re, subprocess, sys
from pathlib import Path

# shortcut: UI is guessed from extensions, add one here when a repo's UI lives elsewhere.
UI = re.compile(r"\.(tsx|jsx|vue|svelte|astro|html?|css|scss|sass|less|erb|hbs|twig|swift|kt|dart)$", re.I)
SKIP = re.compile(r"(^|/)\.agent/|(^|/)(tests?|__tests__|e2e|cypress|playwright)/|\.(test|spec|stories)\.[a-z]+$")
IMAGE = re.compile(r"\.(png|jpe?g|webp)$", re.I)
RECORDING = re.compile(r"\.(gif|webm|mp4|mov)$", re.I)
INLINE = re.compile(r"\.(png|jpe?g|webp|gif)$", re.I)  # GitHub renders these in the body
MEDIA = re.compile(r"\.(png|jpe?g|webp|gif|webm|mp4|mov)$", re.I)
ITEM = re.compile(r"^\s*\d+\.\s+(.*)$", re.M)
TICKED = re.compile(r"`([^`/]+)`")
NOT_SHOWN = re.compile(r"^Not shown:\s*\S", re.M)


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout.strip()


def github_url(repo):
    remote = git(repo, "remote", "get-url", "origin")
    m = re.search(r"github\.com[:/](.+?)(\.git)?$", remote)
    if not m:
        sys.exit(f"origin is not a GitHub remote: {remote}")
    return f"https://github.com/{m.group(1)}"


def walk_order(text):
    """Media file names the numbered items of evidence.md name, in first-seen order.
    shortcut: a name with a / is read as a source path and skipped, so the list cannot
    name a file in another folder; use bare names for the files in evidence/."""
    seen = []
    for item in ITEM.findall(text):
        for name in TICKED.findall(item):
            if MEDIA.search(name) and name not in seen:
                seen.append(name)
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--feature", required=True, type=Path)
    ap.add_argument("--base", required=True)
    ap.add_argument("--repo", default=".", type=Path)
    a = ap.parse_args()

    root = Path(git(a.repo, "rev-parse", "--show-toplevel"))
    changed = git(root, "diff", "--name-only", f"{a.base}...HEAD").splitlines()
    ui = [p for p in changed if UI.search(p) and not SKIP.search(p)]
    if not ui:
        print("No UI change in this PR, so there is no visual proof.")
        return

    evidence = (a.feature if a.feature.is_absolute() else Path.cwd() / a.feature).resolve() / "evidence"
    rel = evidence.relative_to(root).as_posix()
    tracked = sorted(git(root, "ls-files", "--", rel).splitlines())
    dirty = git(root, "status", "--porcelain", "--", rel)

    missing = []
    if f"{rel}/evidence.md" not in tracked:
        missing.append(f"{rel}/evidence.md")
    if not any(IMAGE.search(p) for p in tracked):
        missing.append(f"a screenshot (.png/.jpg/.webp) in {rel}/")
    if not any(RECORDING.search(p) for p in tracked):
        missing.append(f"a recording (.gif/.webm/.mp4/.mov) in {rel}/")
    if dirty:
        missing.append(f"commit and push the changes in {rel}/:\n{dirty}")
    text = ""
    order = []
    if f"{rel}/evidence.md" in tracked:
        text = (evidence / "evidence.md").read_text().strip()
        order = walk_order(text)
        files = {p.rsplit("/", 1)[-1] for p in tracked if p != f"{rel}/evidence.md"}
        if not order:
            missing.append("a numbered `Walk order:` list in evidence.md naming each file in backticks")
        if not NOT_SHOWN.search(text):
            missing.append("a `Not shown:` line in evidence.md (write `Not shown: None.` when nothing is missing)")
        missing += [f"evidence.md names `{n}` but it is not committed in {rel}/" for n in order if n not in files]
        missing += [f"{n} is committed but evidence.md does not list it" for n in sorted(files - set(order)) if MEDIA.search(n)]
    if missing:
        print("UI changed (" + ", ".join(ui[:5]) + ("…" if len(ui) > 5 else "") + ") but the visual proof is incomplete:",
              *("- " + m for m in missing), sep="\n", file=sys.stderr)
        sys.exit(1)

    base_url = f"{github_url(root)}/blob/{git(root, 'rev-parse', 'HEAD')}"
    out = ["## Visual proof", "", re.sub(r"^#+ ", "### ", text, flags=re.M), ""]
    by_name = {p.rsplit("/", 1)[-1]: p for p in tracked}
    for name in order:
        p = by_name[name]
        url = f"{base_url}/{p}?raw=true"
        out.append(f"![{name}]({url})" if INLINE.search(p) else f"[▶ {name}]({url})")
    print("\n".join(out))


if __name__ == "__main__":
    main()
