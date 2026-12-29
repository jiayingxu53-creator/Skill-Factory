# Commercial License Redlines for Skill Development

Audit every direct and transitive dependency **in Stage 1 (before writing code)** when the Skill is intended for closed-source commercial use or external distribution.

## 1. Permissive Whitelist (Safe for Bundling & Commercial Use)
- **MIT**
- **BSD-2-Clause / BSD-3-Clause**
- **Apache-2.0** (keep NOTICE/license attribution in `THIRD_PARTY_LICENSES.md`)
- **ISC / PSF-2.0 / HPND / MIT-CMU / Unlicense / CC0**

## 2. Redline / Restricted Licenses (Do NOT Bundle or Hard-Import)
- **AGPL-3.0** (e.g., `PyMuPDF` / `fitz`, `pymupdf4llm`): Strong network copyleft; forces open-sourcing or paid commercial license. **Replace with `pypdf` (BSD-3) + `pypdfium2` (Apache-2.0/BSD-3) + `pdfplumber` (MIT).**
- **GPL-2.0 / GPL-3.0** (e.g., `extract-msg`, `marker-pdf`, `pandoc` binary): Strong copyleft. Do not bundle or import in Python; replace with permissive equivalents (e.g., `olefile` BSD-2-Clause) or treat as optional external user-installed CLI only.
- **LGPL-2.1 / LGPL-3.0** (e.g., `py7zr`): Weak copyleft; do not vendor/bundle inside a closed-source skill package.
- **Proprietary / Non-free / Revenue-capped licenses** (e.g., `unrar`, `RAIL-M`, custom commercial MAU/revenue threshold licenses): Do not bundle; document clearly if referenced as an external optional backend.

## 3. Required Compliance Artifacts
Every commercially distributable Skill/Plugin must ship with:
1. Root `LICENSE` (e.g., MIT)
2. `THIRD_PARTY_LICENSES.md` listing all core, vendored, and optional packages with exact license identifiers
3. `requirements-commercial.txt` containing strictly whitelisted permissive dependencies only
