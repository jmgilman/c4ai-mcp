#!/usr/bin/env python3
"""
AI Context Deployment Script

This script deploys AI context files to a target git repository by:
1. Validating the current directory is within a git repository
2. Finding the git repository root
3. Cleaning existing .ai and .cursor/rules directories
4. Copying files from this repository to the target
5. Ensuring .gitignore contains appropriate ignore rules

Usage:
    uv run python deploy_ai_context.py [target_directory]

    If no target_directory is provided, the script will use the current directory.
    If target_directory is provided, the script will use that directory instead.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Optional


def run_command(
    cmd: List[str], cwd: Optional[Path] = None
) -> subprocess.CompletedProcess:
    """Run a command and return the result."""
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, cwd=cwd, check=True
        )
        return result
    except subprocess.CalledProcessError as e:
        print(f"Error running command {' '.join(cmd)}: {e}")
        print(f"stdout: {e.stdout}")
        print(f"stderr: {e.stderr}")
        raise


def is_git_repo(path: Path) -> bool:
    """Check if the given path is within a git repository."""
    try:
        result = run_command(["git", "rev-parse", "--git-dir"], cwd=path)
        return True
    except subprocess.CalledProcessError:
        return False


def get_git_root(path: Path) -> Path:
    """Get the absolute path to the git repository root."""
    try:
        result = run_command(["git", "rev-parse", "--show-toplevel"], cwd=path)
        return Path(result.stdout.strip()).resolve()
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to get git root: {e}")


def clean_directory(path: Path) -> None:
    """Remove all files and directories within the given path."""
    if path.exists():
        print(f"Cleaning directory: {path}")
        shutil.rmtree(path)
    else:
        print(f"Directory does not exist, skipping: {path}")


def copy_files_with_exclusions(
    src: Path, dst: Path, exclude_dirs: List[str], exclude_files: List[str] = None
) -> None:
    """Copy files from src to dst, excluding specified directories and files."""
    if exclude_files is None:
        exclude_files = []

    if not src.exists():
        print(f"Source directory does not exist: {src}")
        return

    print(f"Copying files from {src} to {dst}")

    # Create destination directory if it doesn't exist
    dst.mkdir(parents=True, exist_ok=True)

    for item in src.iterdir():
        # Skip excluded directories
        if item.name in exclude_dirs:
            print(f"Skipping excluded directory: {item.name}")
            continue

        # Skip excluded files
        if item.name in exclude_files:
            print(f"Skipping excluded file: {item.name}")
            continue

        if item.is_file():
            shutil.copy2(item, dst / item.name)
            print(f"Copied file: {item.name}")
        elif item.is_dir():
            # Recursively copy directories (except excluded ones)
            new_dst = dst / item.name
            copy_files_with_exclusions(item, new_dst, exclude_dirs, exclude_files)


def ensure_gitignore_contains_rules(gitignore_path: Path, rules: List[str]) -> None:
    """Ensure .gitignore contains the specified rules."""
    existing_rules = set()

    if gitignore_path.exists():
        with open(gitignore_path, "r") as f:
            existing_rules = {line.strip() for line in f.readlines()}

    # Add missing rules
    missing_rules = [rule for rule in rules if rule not in existing_rules]

    if missing_rules:
        print(f"Adding missing rules to {gitignore_path}")
        with open(gitignore_path, "a") as f:
            for rule in missing_rules:
                f.write(f"{rule}\n")
                print(f"Added rule: {rule}")
    else:
        print(f"All required rules already exist in {gitignore_path}")


def main():
    """Main function to orchestrate the deployment process."""
    parser = argparse.ArgumentParser(
        description="Deploy AI context files to a git repository"
    )
    parser.add_argument(
        "target_directory",
        nargs="?",
        help="Target directory to deploy to (defaults to current directory)",
    )
    args = parser.parse_args()

    print("🚀 Starting AI Context Deployment")
    print("=" * 50)

    # Determine target directory
    if args.target_directory:
        target_dir = Path(args.target_directory).resolve()
        print(f"Using specified target directory: {target_dir}")
    else:
        target_dir = Path.cwd()
        print(f"Using current directory as target: {target_dir}")

    # Step 1: Check if target directory is in a git repository
    if not is_git_repo(target_dir):
        print("❌ Error: Target directory is not within a git repository")
        print("Please specify a directory within a git repository")
        sys.exit(1)

    print("✅ Confirmed: Target directory is within a git repository")

    # Step 2: Find the git repository root
    try:
        git_root = get_git_root(target_dir)
        print(f"✅ Git repository root: {git_root}")
    except RuntimeError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

    # Step 3: Clean existing directories
    ai_dir = git_root / ".ai"
    cursor_rules_dir = git_root / ".cursor" / "rules"

    print("\n🧹 Cleaning existing directories...")
    clean_directory(ai_dir)
    clean_directory(cursor_rules_dir)

    # Step 4: Copy files from this repository
    print("\n📁 Copying files from this repository...")

    # Get the directory where this script is located (the source repository)
    script_dir = Path(__file__).parent.resolve()
    print(f"Source repository: {script_dir}")

    # Copy files to .ai directory (excluding dot directories and README.md)
    exclude_dirs = [".ai", ".stfolder", ".git", ".cursor"]
    exclude_files = ["README.md", "copy.py"]
    copy_files_with_exclusions(script_dir, ai_dir, exclude_dirs, exclude_files)

    # Copy .cursor/rules files
    source_cursor_rules = script_dir / ".cursor" / "rules"
    if source_cursor_rules.exists():
        copy_files_with_exclusions(source_cursor_rules, cursor_rules_dir, [], [])
    else:
        print("⚠️  Warning: Source .cursor/rules directory does not exist")

    # Step 5: Ensure .gitignore contains appropriate rules
    print("\n📝 Ensuring .gitignore contains appropriate rules...")
    gitignore_path = git_root / ".gitignore"

    ignore_rules = [".ai/", ".cursor/"]

    ensure_gitignore_contains_rules(gitignore_path, ignore_rules)

    print("\n✅ Deployment completed successfully!")
    print(f"📂 Files deployed to: {ai_dir}")
    print(f"📂 Rules deployed to: {cursor_rules_dir}")
    print(f"📝 Gitignore updated: {gitignore_path}")


if __name__ == "__main__":
    main()
