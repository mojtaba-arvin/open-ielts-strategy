#!/usr/bin/env python3
"""Install the repository's advisory native commit-msg hook."""
from __future__ import annotations
import argparse
import subprocess
import sys
from pathlib import Path

def install_hook(repository_root: Path) -> Path:
    hooks_value = subprocess.check_output(
        ["git", "rev-parse", "--git-path", "hooks"], cwd=repository_root, text=True
    ).strip()
    hooks_dir = Path(hooks_value)
    if not hooks_dir.is_absolute():
        hooks_dir = (repository_root / hooks_dir).resolve()
    hooks_dir.mkdir(parents=True, exist_ok=True)
    source = repository_root / "scripts" / "hooks" / "commit-msg"
    destination = hooks_dir / "commit-msg"
    content = source.read_text(encoding="utf-8")
    if destination.exists():
        if destination.read_text(encoding="utf-8") == content:
            return destination
        raise FileExistsError(f"{destination} already exists; merge the hook manually to preserve it")
    destination.write_text(content, encoding="utf-8")
    destination.chmod(destination.stat().st_mode | 0o111)
    return destination

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        installed = install_hook(args.repo.resolve())
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"could not install commit-msg hook: {exc}", file=sys.stderr)
        return 1
    print(f"installed advisory commit-msg hook: {installed}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
