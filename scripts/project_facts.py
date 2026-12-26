#!/usr/bin/env python3
"""Angular version, project style, and new lines that do not fit them.

Reads committed code through git only. Heuristic: confirm every flag in the code.
Python 3.9+, no dependencies.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import PurePosixPath

# name, regex, first version, first stable version, file suffix
FEATURES = [
    ("standalone component", r"\bstandalone\s*:\s*true", 14.0, 15.0, ".ts"),
    ("inject()", r"(?<![\w.])inject\s*\(", 14.0, 14.0, ".ts"),
    ("signals", r"(?<![\w.])(signal|computed)\s*(<[^()]*>)?\(", 16.0, 17.0, ".ts"),
    ("effect()", r"(?<![\w.])effect\s*\(\s*(async\s*)?\(", 16.0, 20.0, ".ts"),
    ("takeUntilDestroyed/DestroyRef", r"\btakeUntilDestroyed\b|\bDestroyRef\b", 16.0, 19.0, ".ts"),
    ("toSignal/toObservable", r"\bto(Signal|Observable)\s*\(", 16.0, 20.0, ".ts"),
    ("required @Input", r"@Input\(\s*\{[^}]*required", 16.0, 16.0, ".ts"),
    ("input()/model()", r"=\s*(input|model)(\.required)?\s*(<[^()]*>)?\(", 17.1, 19.0, ".ts"),
    ("output()", r"=\s*output\s*(<[^()]*>)?\(", 17.3, 19.0, ".ts"),
    ("signal queries", r"=\s*(viewChild|viewChildren|contentChild|contentChildren)(\.required)?\s*[<(]", 17.2, 19.0, ".ts"),
    ("built-in control flow", r"(?<![\w.])@(if|for|switch|defer)\b\s*[({]", 17.0, 18.0, ".html"),
    ("@let", r"(?<![\w.])@let\s+\w+\s*=", 18.1, 19.0, ".html"),
    ("linkedSignal/resource", r"(?<![\w.])(linkedSignal|resource|rxResource|httpResource)\s*(<[^()]*>)?\(", 19.0, 22.0, ".ts"),
]
STYLES = [
    ("*ngIf/*ngFor", r"\*ng(If|For)\b"),
    ("constructor injection", r"constructor\s*\(\s*(private|public|protected|readonly)"),
    ("takeUntil(destroy$)", r"\btakeUntil\s*\("),
    ("manual unsubscribe()", r"\.unsubscribe\s*\("),
    ("async pipe", r"\|\s*async\b"),
]


def git(*args, check=True):
    result = subprocess.run(["git", "-c", "core.quotepath=false", *args],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and result.returncode:
        sys.exit(f"git {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout if not result.returncode else ""


def versions(ref):
    found = {}
    for path in git("ls-tree", "-r", "--name-only", "--full-tree", ref).splitlines():
        if PurePosixPath(path).name != "package.json" or "node_modules" in path:
            continue
        try:
            data = json.loads(git("show", f"{ref}:{path}"))
        except ValueError:
            continue
        deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
        if "@angular/core" in deps:
            found[path] = deps
    return found


def number(spec):
    match = re.search(r"(\d+)(?:\.(\d+))?", spec)
    return float(f"{match[1]}.{match[2] or 0}") if match else None


def base_files(ref):
    paths = git("ls-tree", "-r", "--name-only", "--full-tree", ref).splitlines()
    for path in paths:
        if path.endswith((".ts", ".html")) and not path.endswith((".spec.ts", ".d.ts")) and "node_modules" not in path:
            yield path, git("show", f"{ref}:{path}")


def is_standalone(text, version):
    if re.search(r"\bstandalone\s*:\s*false", text):
        return False
    return version >= 19 or bool(re.search(r"\bstandalone\s*:\s*true", text))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True)
    parser.add_argument("--target", default="HEAD")
    args = parser.parse_args()

    before, after = versions(args.base), versions(args.target)
    if not after:
        sys.exit("No package.json with @angular/core found.")
    if len(after) > 1:
        print("NOTE: several Angular apps; flags use the lowest version. Check each app.")
    version = min(filter(None, (number(d["@angular/core"]) for d in after.values())), default=None)
    if version is None:
        sys.exit("Cannot parse the @angular/core version.")
    for path, deps in after.items():
        print(f"VERSION {path}: @angular/core {deps['@angular/core']}")

    print("\nDEPENDENCY CHANGES")
    for path, deps in after.items():
        old = before.get(path, {})
        for name in sorted(set(old) | set(deps)):
            if old.get(name) != deps.get(name):
                print(f"  {path}: {name} {old.get(name, '(none)')} -> {deps.get(name, '(removed)')}")

    usage = {name: 0 for name, *_ in FEATURES + STYLES}
    standalone = components = modules = 0
    for path, text in base_files(args.base):
        for name, pattern, *_ in FEATURES + STYLES:
            usage[name] += bool(re.search(pattern, text))
        if "@Component(" in text:
            components += 1
            standalone += is_standalone(text, version)
        modules += "@NgModule(" in text
    print(f"\nBASE STYLE (files using it)\n  NgModules: {modules}; standalone components: {standalone}/{components}")
    for name, count in usage.items():
        if count and name != "standalone component":
            print(f"  {name}: {count}")

    print("\nFLAGS ON NEW LINES")
    flags, current, line_no = [], None, 0
    diff = git("diff", "--unified=0", "--no-color", "--find-renames",
               "--src-prefix=a/", "--dst-prefix=b/", f"{args.base}...{args.target}")
    for line in diff.splitlines():
        if line.startswith("diff --git"):
            current = None
        elif line.startswith("+++ "):
            current = line[6:].rstrip("\t") if line.startswith("+++ b/") else None
        elif hunk := re.match(r"@@ -\S+ \+(\d+)", line):
            line_no = int(hunk[1])
        elif current and line.startswith("+"):
            code = line[1:]
            if not current.endswith(".spec.ts") and not code.lstrip().startswith(("//", "*", "/*")):
                for name, pattern, first, stable, suffix in FEATURES:
                    # inline templates live in .ts files
                    if not (current.endswith(suffix) or (suffix == ".html" and current.endswith(".ts"))):
                        continue
                    if not re.search(pattern, code):
                        continue
                    where = f"{current}:{line_no} {name}"
                    if version < first:
                        flags.append(f"  NOT SUPPORTED {where} (needs {first})")
                    elif version < stable:
                        flags.append(f"  PREVIEW {where} (stable from {stable})")
                    elif not usage[name] and not (name == "standalone component" and standalone):
                        flags.append(f"  NEW STYLE {where} (not used on base)")
            line_no += 1

    new_files = git("diff", "--name-only", "--diff-filter=A", f"{args.base}...{args.target}").splitlines()
    for path in new_files:
        if path.endswith(".ts") and not path.endswith(".spec.ts"):
            text = git("show", f"{args.target}:{path}", check=False)
            if "@Component(" in text and components:
                new = is_standalone(text, version)
                if new and standalone * 2 < components:
                    flags.append(f"  NEW STYLE {path} standalone component in an NgModule-based project")
                elif not new and standalone * 2 > components:
                    flags.append(f"  NEW STYLE {path} NgModule component in a standalone project")
    print("\n".join(flags) if flags else "  none found (still review by hand)")


if __name__ == "__main__":
    main()
