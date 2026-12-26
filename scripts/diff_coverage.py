#!/usr/bin/env python3
"""Unit test line coverage for a branch's changed lines and the modules it touches.

Reads an existing lcov.info. Writes nothing. Python 3.9+, no dependencies.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath


def git(*args):
    result = subprocess.run(["git", "-c", "core.quotepath=false", *args],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode:
        sys.exit(f"NOT MEASURED: git {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout


def is_source(path):
    return path.endswith(".ts") and not path.endswith((".spec.ts", ".d.ts"))


def changed_lines(base, target):
    files, current = {}, None
    diff = git("diff", "--unified=0", "--find-renames", "--no-color",
               "--src-prefix=a/", "--dst-prefix=b/", f"{base}...{target}")
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[4:].rstrip("\t")
            current = path[2:] if path.startswith("b/") and is_source(path[2:]) else None
        elif current and (hunk := re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)):
            start, count = int(hunk[1]), int(hunk[2] or 1)
            files.setdefault(current, set()).update(range(start, start + count))
    return files


def read_lcov(reports, repo_files, root):
    coverage = {}
    for report in reports:
        current = None
        for line in report.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("SF:"):
                source = line[3:].strip().replace("\\", "/")
                prefix = root.as_posix() + "/"
                if source.lower().startswith(prefix.lower()):
                    source = source[len(prefix):]
                if source in repo_files:
                    current = source
                else:  # project in a subfolder: accept only an unambiguous suffix
                    matches = [f for f in repo_files if f.endswith("/" + source)]
                    current = matches[0] if len(matches) == 1 else None
            elif line.startswith("DA:") and current:
                number, hits = line[3:].split(",")[:2]
                lines = coverage.setdefault(current, {})
                lines[int(number)] = max(int(hits), lines.get(int(number), 0))
    return coverage


def module_dir(path, repo_files):
    """Nearest folder holding a *.module.ts, otherwise the file's own folder."""
    for folder in PurePosixPath(path).parents:
        if str(folder) in (".", "src", "src/app"):
            break
        if any(f.endswith(".module.ts") and PurePosixPath(f).parent == folder for f in repo_files):
            return str(folder)
    return str(PurePosixPath(path).parent)


def percent(covered, total):
    return f"{100 * covered / total:.0f}% ({covered}/{total} lines)" if total else "n/a (no measurable lines)"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--target", default="HEAD")
    parser.add_argument("--lcov", help="path to lcov.info (default: search coverage folders)")
    args = parser.parse_args()

    root = Path(git("rev-parse", "--show-toplevel").strip()).resolve()
    os.chdir(root)

    if git("rev-parse", f"{args.target}^{{commit}}") != git("rev-parse", "HEAD"):
        sys.exit("NOT MEASURED: the target branch is not checked out.")
    dirty = [l for l in git("status", "--porcelain", "--untracked-files=all").splitlines()
             if l.rstrip('"').endswith((".ts", ".html")) and "coverage/" not in l]
    if dirty:
        sys.exit("NOT MEASURED: uncommitted source changes:\n" + "\n".join(dirty))

    if args.lcov:
        reports = [Path(args.lcov).resolve()]
    else:
        reports = [p for p in root.rglob("lcov.info")
                   if "node_modules" not in p.parts and "coverage" in p.parts]
    committed = int(git("log", "-1", "--format=%ct").strip())
    reports = [p for p in reports if p.is_file() and p.stat().st_mtime >= committed]
    if not reports:
        sys.exit("NOT MEASURED: no lcov.info newer than the last commit. Run the tests with coverage "
                 "(lcov reporter enabled) first.")

    repo_files = set(git("ls-files").splitlines())
    changed = changed_lines(args.base, args.target)
    if not changed:
        sys.exit("No changed TypeScript source files: line coverage does not apply.")
    coverage = read_lcov(reports, repo_files, root)

    print("TASK (changed TypeScript lines)")
    total_hit = total = 0
    for path, lines in sorted(changed.items()):
        if path not in coverage:
            print(f"  {path}: NOT IN COVERAGE REPORT (likely no test loads it)")
            continue
        measured = sorted(n for n in lines if n in coverage[path])
        missed = [n for n in measured if not coverage[path][n]]
        total += len(measured)
        total_hit += len(measured) - len(missed)
        note = f"  untested lines: {', '.join(map(str, missed))}" if missed else ""
        print(f"  {path}: {percent(len(measured) - len(missed), len(measured))}{note}")
    absent = sum(path not in coverage for path in changed)
    warning = f" - EXCLUDES {absent} file(s) not in the report, so real coverage is lower" if absent else ""
    print(f"  TASK TOTAL: {percent(total_hit, total)}{warning}")

    print("MODULES (all lines)")
    for folder in sorted({module_dir(p, repo_files) for p in changed}):
        inside = [f for f in repo_files if f.startswith(folder + "/") and is_source(f)]
        hits = [h for f in inside for h in coverage.get(f, {}).values()]
        missing = sum(f not in coverage for f in inside)
        note = f" - {missing} file(s) not in the report" if missing else ""
        print(f"  {folder}: {percent(sum(h > 0 for h in hits), len(hits))}{note}")
    print("HTML templates are not measured.")


if __name__ == "__main__":
    main()
