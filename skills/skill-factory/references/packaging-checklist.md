# Shareable Skill & Plugin Packaging Checklist

Before delivering any shareable `.zip` bundle or pushing to GitHub, verify every item below:

- [ ] **Manifest valid**: `plugin.json` parses cleanly as JSON/JSONC and contains only supported top-level fields (`name`, `displayName`, `version`, `description`, `logo`, `suggestedPrompts`, `author`, `homepage`, `repository`, `disabled`).
- [ ] **Portability**: Zero hardcoded personal paths (e.g., `C:\Users\<username>`, `/Users/<username>`, `/home/<username>`) in `SKILL.md`, `README.md`, scripts, or tests.
- [ ] **Cleanliness**: Zero `__pycache__/`, `*.pyc`, `*.pyo`, `.git/`, `.DS_Store`, `Thumbs.db`, or temporary test output files inside the archive.
- [ ] **Commercial license safety**: Zero GPL/AGPL imports (such as `import fitz`, `import extract_msg`) in bundled source code; `LICENSE`, `THIRD_PARTY_LICENSES.md`, and `requirements-commercial.txt` are included.
- [ ] **Dual distribution outputs**:
  - `<name>-v<version>-plugin.zip` (full Antigravity Plugin layout with `plugin.json` + `skills/<skill>/...`)
  - `<name>-v<version>-skill.zip` (standalone Skill layout with `<skill>/SKILL.md` at archive root)
  - `SHA256SUMS.txt`
- [ ] **Standalone verification**: Extract the `.zip` into a fresh temporary directory and run `python -m unittest discover` (if tests exist) with `exit code 0`.
