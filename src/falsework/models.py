from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any, Dict, Optional

@dataclass
class Finding:
    rule_id: str
    title: str
    severity: str  # high|medium|low
    confidence: str  # high|medium|low
    file: str
    line: int
    column: int
    evidence: str
    explanation: str
    remediation: str
    kind: str = "heuristic"  # confirmed|heuristic

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class ScanResult:
    root: str
    files_scanned: int
    findings: list[Finding]
    errors: list[Dict[str,str]]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "product": "falsework-open-core",
            "version": "0.1.0",
            "root": self.root,
            "files_scanned": self.files_scanned,
            "findings": [f.to_dict() for f in self.findings],
            "errors": self.errors,
            "summary": {
                "total_findings": len(self.findings),
                "by_severity": {
                    "high": sum(1 for f in self.findings if f.severity=="high"),
                    "medium": sum(1 for f in self.findings if f.severity=="medium"),
                    "low": sum(1 for f in self.findings if f.severity=="low"),
                }
            }
        }
