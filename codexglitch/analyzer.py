import ast
import os
from typing import List, Dict, Any
from .rules import ALL_RULE_CLASSES

class Finding:
    def __init__(self, filename: str, line: int, column: int, category: str, 
                 rule_id: str, severity: str, message: str, suggestion: str):
        self.filename = filename
        self.line = line
        self.column = column
        self.category = category
        self.rule_id = rule_id
        self.severity = severity
        self.message = message
        self.suggestion = suggestion

    def to_dict(self) -> Dict[str, Any]:
        return {
            "filename": self.filename,
            "line": self.line,
            "column": self.column,
            "category": self.category,
            "rule_id": self.rule_id,
            "severity": self.severity,
            "message": self.message,
            "suggestion": self.suggestion,
        }

class CodeAnalyzer:
    def __init__(self):
        pass

    def analyze_source(self, code: str, filename: str = "<string>") -> List[Dict[str, Any]]:
        findings = []
        try:
            tree = ast.parse(code, filename=filename)
        except SyntaxError as exc:
            return [{
                "filename": filename,
                "line": exc.lineno or 1,
                "column": exc.offset or 0,
                "category": "SYNTAX",
                "rule_id": "SYN001",
                "severity": "CRITICAL",
                "message": f"Syntax error: {exc.msg}",
                "suggestion": "Fix syntax error before running static analysis."
            }]

        for rule_cls in ALL_RULE_CLASSES:
            visitor = rule_cls(filename=filename)
            visitor.visit(tree)
            findings.extend(visitor.findings)

        # Sort findings by line number
        findings.sort(key=lambda x: (x["line"], x["column"]))
        return findings

    def analyze_file(self, filepath: str) -> List[Dict[str, Any]]:
        if not os.path.exists(filepath):
            return [{
                "filename": filepath,
                "line": 1,
                "column": 0,
                "category": "IO_ERROR",
                "rule_id": "IO001",
                "severity": "CRITICAL",
                "message": f"File not found: {filepath}",
                "suggestion": "Verify file path exists."
            }]

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                code = f.read()
        except Exception as exc:
            return [{
                "filename": filepath,
                "line": 1,
                "column": 0,
                "category": "IO_ERROR",
                "rule_id": "IO002",
                "severity": "CRITICAL",
                "message": f"Could not read file: {str(exc)}",
                "suggestion": "Check file permissions and encoding."
            }]

        return self.analyze_source(code, filename=filepath)

    def analyze_directory(self, dirpath: str) -> List[Dict[str, Any]]:
        all_findings = []
        for root, _, files in os.walk(dirpath):
            for file in files:
                if file.endswith(".py"):
                    full_path = os.path.join(root, file)
                    all_findings.extend(self.analyze_file(full_path))
        return all_findings

def scan_file(filepath: str) -> List[Dict[str, Any]]:
    analyzer = CodeAnalyzer()
    return analyzer.analyze_file(filepath)

def scan_code(code: str, filename: str = "<string>") -> List[Dict[str, Any]]:
    analyzer = CodeAnalyzer()
    return analyzer.analyze_source(code, filename=filename)
