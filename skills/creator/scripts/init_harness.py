# /// script
# requires-python = ">=3.9"
# ///
"""
Initialize a structured AI-agent harness in a target repository.

Copies template files from the creator skill into the target
repo, preserving existing files unless --force is used.

Usage:
    uv run init_harness.py <target-repo-path> [options]

Options:
    --force       Overwrite existing harness files
    --minimal     Copy only core files (AGENTS.md, CLAUDE.md, feature_list.json,
                  claude-progress.md, init.sh)
    --dry-run     Show what would be copied without writing anything
    --no-chmod    Skip making init.sh executable
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = SKILL_DIR / "templates"

CORE_FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    "feature_list.json",
    "claude-progress.md",
    "init.sh",
]

EXTENDED_FILES = [
    "session-handoff.md",
    "clean-state-checklist.md",
    "evaluator-rubric.md",
    "spec-diff.md",
    "task-template.md",
    "change-request.md",
    "harness-constitution.yaml",
    "code-style-rules.yaml",
    "research-brief.md",
    "contracts.md",
    "dependency-graph.md",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Initialize a structured AI-agent harness in a target repository.",
    )
    parser.add_argument(
        "target",
        type=str,
        help="Path to the target repository root.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing harness files.",
    )
    parser.add_argument(
        "--minimal",
        action="store_true",
        help="Copy only core files (AGENTS.md, CLAUDE.md, feature_list.json, "
        "claude-progress.md, init.sh).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be copied without writing anything.",
    )
    parser.add_argument(
        "--no-chmod",
        action="store_true",
        help="Skip making init.sh executable.",
    )
    return parser.parse_args()


def check_templates_exist() -> None:
    """Verify the templates directory exists and contains expected files."""
    if not TEMPLATES_DIR.is_dir():
        print(f"ERROR: Templates directory not found: {TEMPLATES_DIR}", file=sys.stderr)
        sys.exit(1)

    missing = []
    for f in CORE_FILES + EXTENDED_FILES:
        if not (TEMPLATES_DIR / f).is_file():
            missing.append(f)

    if missing:
        print(
            f"WARNING: Missing template files: {', '.join(missing)}",
            file=sys.stderr,
        )


def detect_existing_harness(target: Path) -> list[str]:
    """Return list of harness files that already exist in the target."""
    all_files = CORE_FILES + EXTENDED_FILES
    return [f for f in all_files if (target / f).is_file()]


def copy_files(
    target: Path,
    files: list[str],
    *,
    force: bool = False,
    dry_run: bool = False,
    no_chmod: bool = False,
) -> dict[str, str]:
    """
    Copy template files to the target directory.

    Returns a dict mapping filename -> action taken (copied/skipped/overwritten).
    """
    results: dict[str, str] = {}

    for filename in files:
        src = TEMPLATES_DIR / filename
        dst = target / filename

        if not src.is_file():
            results[filename] = "missing-template"
            continue

        if dst.is_file() and not force:
            results[filename] = "skipped (exists)"
            continue

        action = "overwritten" if dst.is_file() else "copied"

        if dry_run:
            results[filename] = f"would be {action}"
        else:
            shutil.copy2(src, dst)
            results[filename] = action

            # Make init.sh executable
            if filename == "init.sh" and not no_chmod:
                os.chmod(dst, 0o755)

    return results


def print_summary(results: dict[str, str], target: Path, *, dry_run: bool) -> None:
    """Print a formatted summary of actions taken."""
    prefix = "[DRY RUN] " if dry_run else ""

    print(f"\n{prefix}Harness initialization summary for: {target}\n")
    print(f"  {'File':<30} {'Action'}")
    print(f"  {'-' * 30} {'-' * 20}")

    for filename, action in results.items():
        print(f"  {filename:<30} {action}")

    copied = sum(1 for a in results.values() if "copied" in a or "overwritten" in a)
    skipped = sum(1 for a in results.values() if "skipped" in a)

    print()
    if dry_run:
        print(f"  Would copy {copied} file(s), skip {skipped} file(s).")
    else:
        print(f"  Copied {copied} file(s), skipped {skipped} file(s).")

    if skipped and not dry_run:
        print("  Use --force to overwrite existing files.")

    print()


def print_next_steps(target: Path, *, minimal: bool) -> None:
    """Print guidance for what to do after initialization."""
    print("Next steps:")
    print()
    print("  1. Customize init.sh with your project's install/test/start commands.")
    print("  2. Update AGENTS.md with your project description and architecture.")
    print("  3. Update CLAUDE.md with your build commands and key file paths.")
    print("  4. Populate feature_list.json with your actual features.")

    if not minimal:
        print("  5. Fill in change-request.md with your goal and constraints.")
        print("  6. Invoke impact-analyzer to produce the spec diff,")
        print("     or fill in spec-diff.md manually.")
        print("  7. Have a human review the spec diff before any coding begins.")
        print("  8. Invoke workflow to start the planner/generator/evaluator loop.")

    print()
    print(f"  Run: cd {target} && ./init.sh")
    print()


def main() -> None:
    args = parse_args()

    target = Path(args.target).resolve()

    if not target.is_dir():
        print(f"ERROR: Target directory does not exist: {target}", file=sys.stderr)
        sys.exit(1)

    check_templates_exist()

    # Detect existing harness files
    existing = detect_existing_harness(target)
    if existing and not args.force and not args.dry_run:
        print(f"Found existing harness files in {target}:")
        for f in existing:
            print(f"  - {f}")
        print()
        print("Use --force to overwrite, or --dry-run to preview.")
        print()

    # Determine which files to copy
    files_to_copy = CORE_FILES if args.minimal else CORE_FILES + EXTENDED_FILES

    # Copy files
    results = copy_files(
        target,
        files_to_copy,
        force=args.force,
        dry_run=args.dry_run,
        no_chmod=args.no_chmod,
    )

    # Print summary
    print_summary(results, target, dry_run=args.dry_run)

    # Print next steps (only if not dry run)
    if not args.dry_run:
        any_copied = any("copied" in a or "overwritten" in a for a in results.values())
        if any_copied:
            print_next_steps(target, minimal=args.minimal)


if __name__ == "__main__":
    main()
