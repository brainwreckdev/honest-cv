#!/usr/bin/env python3
"""Report which tools the cv-from-pdf skill needs are present, and how to install the rest
on this computer.

    python3 check_tools.py            # human-readable report
    python3 check_tools.py --github   # also require the GitHub CLI, signed in

It only looks; it installs nothing. Exit status is 0 when everything required is present and
1 otherwise. On Windows, run it with `py` or `python` if `python3` is not a command.
"""
import platform
import re
import shutil
import subprocess
import sys

MIN_TYPST = (0, 15, 1)


def run(*cmd):
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=20)
        return out.returncode, (out.stdout + out.stderr).strip()
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""


def detect():
    """Return (system, package manager or None)."""
    system = platform.system()  # Darwin, Linux, Windows
    managers = {"Darwin": ["brew"], "Windows": ["winget"]}.get(system, ["apt-get", "dnf", "brew"])
    return system, next((m for m in managers if shutil.which(m)), None)


# Install commands for the common package managers; any other gets the fallback text.
# None means "this manager has no package; see fallback".
INSTALL = {
    "typst": {"brew": "brew install typst", "winget": "winget install --id Typst.Typst -e", "apt-get": None, "dnf": None},
    "poppler": {"brew": "brew install poppler", "winget": "winget install --id oschwartz10612.Poppler -e",
                "apt-get": "sudo apt-get install -y poppler-utils", "dnf": "sudo dnf install -y poppler-utils"},
    "gh": {"brew": "brew install gh", "winget": "winget install --id GitHub.cli -e",
           "apt-get": "sudo apt-get install -y gh", "dnf": "sudo dnf install -y gh"},
    "git": {"brew": "brew install git", "winget": "winget install --id Git.Git -e",
            "apt-get": "sudo apt-get install -y git", "dnf": "sudo dnf install -y git"},
}

FALLBACK = {
    "typst": (
        "No package from this system's package manager. Use your own package manager if it has "
        "Typst 0.15.1 or newer, or `cargo install --locked typst-cli` (needs Rust), or download the "
        "binary for this machine from https://github.com/typst/typst/releases, unpack it and put "
        "`typst` in a folder on PATH such as ~/.local/bin. Confirm with the user before "
        "downloading."
    ),
    "poppler": (
        "Install the Poppler tools with this system's package manager (the package is called "
        "poppler, poppler-utils or poppler-tools), or see https://poppler.freedesktop.org; "
        "pdftotext, pdftoppm, pdfinfo, pdffonts, pdftohtml and pdfdetach must be on PATH. Confirm with the "
        "user before downloading."
    ),
    "gh": "See https://cli.github.com for this system's installer.",
    "git": "See https://git-scm.com/downloads.",
}

NO_MANAGER = {
    "Darwin": "No Homebrew found. Install it from https://brew.sh (ask the user first; it needs "
              "their password), then run this check again.",
    "Windows": "No winget found. It comes with 'App Installer' from the Microsoft Store on "
               "Windows 10 and 11.",
    "Linux": "No apt-get, dnf or Homebrew found; use this system's own package manager, or the notes below.",
}


def how(tool, manager):
    cmd = INSTALL[tool].get(manager) if manager else None
    return cmd or FALLBACK[tool]


def main():
    need_github = "--github" in sys.argv
    system, manager = detect()
    arch = platform.machine()
    print(f"system: {system} {platform.release()} ({arch})   package manager: {manager or 'none found'}")
    if not manager:
        print(f"  note: {NO_MANAGER.get(system, NO_MANAGER['Linux'])}")
    missing = []

    def line(ok, name, detail, fix=None):
        mark = "ok     " if ok else "MISSING"
        print(f"  {mark} {name:<12} {detail}")
        if not ok and fix:
            print(f"          -> {fix}")
        if not ok:
            missing.append(name)

    # git
    line(bool(shutil.which("git")), "git", "version control", how("git", manager))

    # typst, with a version floor
    if shutil.which("typst"):
        _, out = run("typst", "--version")
        m = re.search(r"(\d+)\.(\d+)\.(\d+)", out)
        version = tuple(map(int, m.groups())) if m else (0, 0, 0)
        ok = version >= MIN_TYPST
        fix = None if ok else "too old; upgrade it, for example: " + how("typst", manager).replace("brew install", "brew upgrade").replace("winget install", "winget upgrade")
        line(ok, "typst", f"{'.'.join(map(str, version))} (need {'.'.join(map(str, MIN_TYPST))}+)", fix)
    else:
        line(False, "typst", "builds the PDF", how("typst", manager))

    # Poppler: the scripts read the original's text, links and hidden text with it, and the
    # pages are rendered with pdftoppm. They all come in one package.
    absent = [t for t in ("pdftotext", "pdftoppm", "pdfinfo", "pdffonts", "pdftohtml", "pdfdetach") if not shutil.which(t)]  # pdftohtml: links.py
    line(not absent, "poppler", "pdftotext, pdftoppm, pdfinfo, pdffonts, pdftohtml, pdfdetach" if not absent else "missing " + ", ".join(absent),
         how("poppler", manager))

    # pypdf: links.py reads where each link lies on the page with it. Without it the links are still listed, less surely.
    try:
        import pypdf  # noqa: F401
        print("  ok      pypdf        links.py reads where each link lies with it")
    except Exception:
        print("  absent  pypdf        optional: without it links.py lists links less surely\n"
              "          -> python3 -m pip install pypdf (where the system's Python refuses: in a virtual environment, or the system's own package, python3-pypdf on Debian and Ubuntu)")

    # GitHub CLI, only when the repository goes to GitHub
    if not need_github:
        pass  # not asked about: a local repository needs no account, and no account is touched
    elif shutil.which("gh"):
        code, _ = run("gh", "auth", "status")
        line(code == 0, "gh", "signed in" if code == 0 else "installed but not signed in",
             "the user runs `gh auth login` themselves (it opens a browser)")
    else:
        line(False, "gh", "GitHub CLI (needed only for a GitHub repository)", how("gh", manager))

    print("\nall required tools present" if not missing else "\nmissing: " + ", ".join(missing))
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # a CV's letters, whatever this computer's own encoding is
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
