#!/usr/bin/env python3
"""Zero-dependency packager & hygiene verifier for Antigravity Plugins and Skills.

Features:
- Validates plugin.json schema (allowed top-level fields only)
- Scans bundled source/docs for leaked personal paths and forbidden AGPL/GPL imports
- Builds <name>-v<version>-plugin.zip, <name>-v<version>-skill.zip, and SHA256SUMS.txt
- Extracts the built plugin zip to a fresh temp dir and runs unittest discovery (if tests exist)
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

ALLOWED_PLUGIN_FIELDS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}

PERSONAL_PATH_RE = re.compile(
    r"(?:[A-Za-z]:\\Users\\[A-Za-z0-9._-]+|/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+)"
)
FORBIDDEN_IMPORTS = [
    (re.compile(r"^\s*(?:import\s+fitz|from\s+fitz\s+import)\b", re.M), "AGPL PyMuPDF (fitz)"),
    (re.compile(r"^\s*(?:import\s+extract_msg|from\s+extract_msg\s+import)\b", re.M), "GPL extract-msg"),
]

SKIP_DIR_NAMES = {"__pycache__", ".git", ".pytest_cache", ".mypy_cache", ".venv", "venv", "node_modules"}
SKIP_SUFFIXES = {".pyc", ".pyo"}
SKIP_FILE_NAMES = {".ds_store", "thumbs.db", "desktop.ini"}


def should_skip(path: Path) -> bool:
    if any(part in SKIP_DIR_NAMES for part in path.parts):
        return True
    if path.suffix.lower() in SKIP_SUFFIXES:
        return True
    if path.name.lower() in SKIP_FILE_NAMES:
        return True
    return False


def validate_plugin_json(plugin_dir: Path) -> dict[str, object]:
    manifest_path = plugin_dir / "plugin.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing plugin.json in {plugin_dir}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("plugin.json must be a JSON object")
    unknown = set(data.keys()) - ALLOWED_PLUGIN_FIELDS
    if unknown:
        raise ValueError(f"Unknown top-level fields in plugin.json: {sorted(unknown)}")
    if not data.get("name"):
        raise ValueError("plugin.json missing required 'name' field")
    return data


def audit_files(plugin_dir: Path, pairs: list[tuple[Path, str]], allow_personal_paths: bool) -> list[str]:
    issues: list[str] = []
    for src_p, arc_name in pairs:
        if "/vendor/" in arc_name:
            continue
        if src_p.suffix.lower() not in {".py", ".md", ".json", ".txt", ".yaml", ".yml", ".ps1", ".sh"}:
            continue
        text = src_p.read_text(encoding="utf-8", errors="ignore")
        if not allow_personal_paths:
            for m in PERSONAL_PATH_RE.finditer(text):
                snippet = m.group(0)
                if "<" in snippet or "username" in snippet.lower() or "your" in snippet.lower():
                    continue
                issues.append(f"Personal path leaked in {arc_name}: {snippet}")
        if src_p.suffix.lower() == ".py" and "/tests/" not in arc_name:
            for pat, label in FORBIDDEN_IMPORTS:
                if pat.search(text):
                    issues.append(f"Forbidden license import ({label}) in {arc_name}")
    return issues


def build_zip(out_zip: Path, pairs: list[tuple[Path, str]]) -> int:
    count = 0
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for src_p, arc_name in sorted(pairs, key=lambda x: x[1]):
            zf.write(src_p, arc_name)
            count += 1
    return count


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate, audit, package, and standalone-test an Antigravity Plugin/Skill."
    )
    parser.add_argument("plugin_dir", type=Path, help="Path to plugin directory containing plugin.json")
    parser.add_argument("-o", "--out", type=Path, required=True, help="Output directory for .zip bundles")
    parser.add_argument("--skill-name", type=str, default="", help="Skill subdirectory name under skills/ (default: plugin name)")
    parser.add_argument("--skip-tests", action="store_true", help="Skip standalone unittest discovery")
    parser.add_argument("--allow-personal-paths", action="store_true", help="Skip personal path leak check")
    args = parser.parse_args(argv)

    plugin_dir = args.plugin_dir.resolve()
    out_dir = args.out.resolve()
    meta = validate_plugin_json(plugin_dir)
    name = str(meta["name"])
    version = str(meta.get("version") or "1.0.0")
    skill_name = args.skill_name or name
    skill_dir = plugin_dir / "skills" / skill_name
    if not (skill_dir / "SKILL.md").is_file():
        raise FileNotFoundError(f"Missing SKILL.md at {skill_dir / 'SKILL.md'}")

    plugin_pairs = [
        (p, f"{name}/{p.relative_to(plugin_dir).as_posix()}")
        for p in plugin_dir.rglob("*")
        if p.is_file() and not should_skip(p)
    ]

    issues = audit_files(plugin_dir, plugin_pairs, allow_personal_paths=args.allow_personal_paths)
    if issues:
        print("[AUDIT FAILED]", file=sys.stderr)
        for iss in issues:
            print(f"  - {iss}", file=sys.stderr)
        return 1
    print(f"[AUDIT OK] Scanned {len(plugin_pairs)} files — zero license redlines or leaked paths.")

    out_dir.mkdir(parents=True, exist_ok=True)
    plugin_zip = out_dir / f"{name}-v{version}-plugin.zip"
    skill_zip = out_dir / f"{name}-v{version}-skill.zip"

    skill_pairs = [
        (p, f"{skill_name}/{p.relative_to(skill_dir).as_posix()}")
        for p in skill_dir.rglob("*")
        if p.is_file() and not should_skip(p)
    ]
    for extra_name in ("README.md", "LICENSE"):
        extra_p = plugin_dir / extra_name
        if extra_p.is_file() and not (skill_dir / extra_name).is_file():
            skill_pairs.append((extra_p, f"{skill_name}/{extra_name}"))

    n_plugin = build_zip(plugin_zip, plugin_pairs)
    n_skill = build_zip(skill_zip, skill_pairs)

    sums: list[str] = []
    for zpath, cnt in ((plugin_zip, n_plugin), (skill_zip, n_skill)):
        digest = hashlib.sha256(zpath.read_bytes()).hexdigest()
        sums.append(f"{digest}  {zpath.name}")
        print(f"[BUILT] {zpath.name} | files={cnt} | size={zpath.stat().st_size / 1024:.1f} KB | sha256={digest}")
    (out_dir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="utf-8")

    if not args.skip_tests:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            with zipfile.ZipFile(plugin_zip, "r") as zf:
                zf.extractall(td_path)
            tests_dir = td_path / name / "skills" / skill_name / "scripts" / "tests"
            if tests_dir.is_dir():
                proc = subprocess.run(
                    [sys.executable, "-m", "unittest", "discover", "-s", str(tests_dir), "-v"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                )
                print(f"[STANDALONE_TESTS] rc={proc.returncode}")
                if proc.returncode != 0:
                    print(proc.stdout)
                    print(proc.stderr, file=sys.stderr)
                    return proc.returncode
            else:
                print("[STANDALONE_TESTS] No scripts/tests directory found; zip extraction verified OK.")

    print(f"\n[DONE] Shareable bundles ready in: {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
