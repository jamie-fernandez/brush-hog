"""Compute a PEP 440 PR release candidate version from Commitizen rules.

Outputs key=value lines suitable for $GITHUB_OUTPUT:
- should_publish=true|false
- rc_version=<next_version>rc<pr_number>.dev<run_number> (when should_publish=true)

When --apply is passed and a version bump is detected, updates pyproject.toml
and src/bushwhacker/__init__.py in-place for the ephemeral CI build.
"""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

from commitizen.config import read_cfg
from commitizen.factory import committer_factory
from commitizen.providers import get_provider
from commitizen.version_schemes import Pep440

INCREMENT_ORDER = ("MAJOR", "MINOR", "PATCH")
PYPROJECT_PATH = Path("pyproject.toml")
INIT_PATH = Path("src/bushwhacker/__init__.py")


def get_pr_commit_messages(base_sha: str, head_sha: str) -> list[str]:
    """Return full commit messages (subject + body) in base_sha..head_sha."""
    raw = subprocess.check_output(
        ["git", "log", "--format=%B%x1e", f"{base_sha}..{head_sha}"],
        text=True,
    )
    return [msg.strip() for msg in raw.split("\x1e") if msg.strip()]


def compute_next_version(messages: list[str]) -> str | None:
    """Return the next PEP 440 version if PR commits warrant a bump, else None."""
    cfg = read_cfg()
    cz = committer_factory(cfg)
    current = Pep440(get_provider(cfg).get_version())
    major_zero = current.major == 0 and bool(cfg.settings.get("major_version_zero", False))
    increments_map = cz.bump_map_major_version_zero if major_zero else cz.bump_map
    pattern = re.compile(cz.bump_pattern, re.MULTILINE)

    found: set[str] = set()
    for message in messages:
        for match in pattern.finditer(message):
            token = match.group(1)
            for key_regex, increment in increments_map.items():
                if re.match(key_regex, token):
                    found.add(increment)
                    break

    for level in INCREMENT_ORDER:
        if level in found:
            return str(current.bump(level))
    return None


def apply_version(rc_version: str) -> None:
    """Patch package version files in the ephemeral CI runner workspace."""
    pyproject = PYPROJECT_PATH.read_text(encoding="utf-8")
    updated_pyproject, count = re.subn(
        r'^version\s*=\s*"[^"]+"',
        f'version = "{rc_version}"',
        pyproject,
        count=1,
        flags=re.MULTILINE,
    )
    if count != 1:
        raise RuntimeError(f"Could not update version in {PYPROJECT_PATH}")
    PYPROJECT_PATH.write_text(updated_pyproject, encoding="utf-8")

    init_text = INIT_PATH.read_text(encoding="utf-8")
    updated_init, init_count = re.subn(
        r'^__version__\s*=\s*"[^"]+"',
        f'__version__ = "{rc_version}"',
        init_text,
        count=1,
        flags=re.MULTILINE,
    )
    if init_count != 1:
        raise RuntimeError(f"Could not update __version__ in {INIT_PATH}")
    INIT_PATH.write_text(updated_init, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-sha", required=True)
    parser.add_argument("--head-sha", required=True)
    parser.add_argument("--pr-number", required=True, type=int)
    parser.add_argument("--run-number", required=True, type=int)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--github-output", type=Path, default=None)
    args = parser.parse_args()

    messages = get_pr_commit_messages(args.base_sha, args.head_sha)
    next_version = compute_next_version(messages)

    if next_version is None:
        lines = ["should_publish=false"]
    else:
        rc_version = f"{next_version}rc{args.pr_number}.dev{args.run_number}"
        if args.apply:
            apply_version(rc_version)
        lines = [
            "should_publish=true",
            f"rc_version={rc_version}",
        ]

    output = "\n".join(lines) + "\n"
    if args.github_output is not None:
        with args.github_output.open("a", encoding="utf-8") as handle:
            handle.write(output)
    print(output, end="")


if __name__ == "__main__":
    main()
