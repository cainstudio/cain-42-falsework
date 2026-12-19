from __future__ import annotations
import os
from pathlib import Path
from typing import List, Optional, Set
from .models import Finding, ScanResult
from .rules.python_rules import check_file

DEFAULT_EXCLUDES = {'.git','__pycache__','.venv','venv','node_modules','dist','build','.mypy_cache','.pytest_cache'}

def _should_skip(path: Path, root: Path, excludes: Set[str]) -> bool:
    parts = path.relative_to(root).parts
    return any(p in excludes for p in parts)

def scan_path(target: str, *, excludes: Optional[List[str]]=None, max_bytes: int=1_000_000) -> ScanResult:
    root = Path(target).resolve()
    ex = set(DEFAULT_EXCLUDES)
    for e in (excludes or []): ex.add(e)
    findings: List[Finding] = []
    errors = []
    files_scanned = 0

    if not root.exists():
        raise FileNotFoundError(str(root))

    paths: List[Path]
    if root.is_file():
        paths = [root]
    else:
        paths = sorted([p for p in root.rglob('*.py') if p.is_file() and not _should_skip(p, root, ex)])

    for p in paths:
        try:
            size = p.stat().st_size
            if size > max_bytes:
                errors.append({'file': str(p), 'error': f'skipped: file too large ({size} bytes > {max_bytes})'})
                continue
            source = p.read_text(encoding='utf-8', errors='replace')
        except Exception as e:
            errors.append({'file': str(p), 'error': str(e)})
            continue
        files_scanned += 1
        try:
            findings.extend(check_file(str(p), source))
        except Exception as e:
            errors.append({'file': str(p), 'error': f'rule error: {e}'})

    # deterministic order
    findings.sort(key=lambda f: (f.file, f.line, f.rule_id))
    return ScanResult(root=str(root), files_scanned=files_scanned, findings=findings, errors=errors)
