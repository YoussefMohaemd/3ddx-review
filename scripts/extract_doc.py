#!/usr/bin/env python3
"""Print a .docx as numbered lines. Images go to the system temp folder, never the project.

Run with --cleanup when the review is done. Python 3.9+, no dependencies.
"""
import argparse
import posixpath
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?")
    parser.add_argument("--cleanup", action="store_true", help="delete extracted images")
    args = parser.parse_args()
    if args.cleanup:
        for folder in Path(tempfile.gettempdir()).glob("3ddx-doc-*"):
            shutil.rmtree(folder, ignore_errors=True)
        return
    if not args.file:
        parser.error("give a .docx file")
    out = None
    try:
        doc = zipfile.ZipFile(args.file)
        body = ET.fromstring(doc.read("word/document.xml"))
    except (OSError, KeyError, zipfile.BadZipFile, ET.ParseError) as error:
        sys.exit(f"Cannot read as .docx: {error}")

    rels = {}
    if "word/_rels/document.xml.rels" in doc.namelist():
        for rel in ET.fromstring(doc.read("word/_rels/document.xml.rels")):
            rels[rel.get("Id")] = rel.get("Target")

    lines = []
    for paragraph in body.iter(f"{W}p"):
        text, images = "", []
        for node in paragraph.iter():
            if node.tag == f"{W}t":
                text += node.text or ""
            elif node.tag in (f"{W}tab", f"{W}br"):
                text += " "
            ref = node.get(f"{R}embed") or (node.get(f"{R}id") if node.tag.endswith("imagedata") else None)
            if ref in rels:
                name = posixpath.normpath(posixpath.join("word", rels[ref])).lstrip("/")
                if name in doc.namelist():
                    out = out or Path(tempfile.mkdtemp(prefix="3ddx-doc-"))
                    target = out / Path(name).name
                    target.write_bytes(doc.read(name))
                    images.append(f"[IMAGE: {target.as_posix()}]")
        line = " ".join(filter(None, [re.sub(r"\s+", " ", text).strip(), *images]))
        if line:
            lines.append(line)

    result = "\n".join(f"L{number}: {line}" for number, line in enumerate(lines, 1))
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(result)


if __name__ == "__main__":
    main()
