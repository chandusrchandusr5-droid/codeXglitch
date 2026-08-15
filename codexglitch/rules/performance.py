import ast

class PerformanceRules(ast.NodeVisitor):
    def __init__(self, filename="<unknown>"):
        self.filename = filename
        self.findings = []
        self.loop_depth = 0

    def add_finding(self, node, rule_id, severity, message, suggestion):
        self.findings.append({
            "filename": self.filename,
            "line": getattr(node, "lineno", 1),
            "column": getattr(node, "col_offset", 0),
            "category": "PERFORMANCE",
            "rule_id": rule_id,
            "severity": severity,
            "message": message,
            "suggestion": suggestion
        })

    def visit_For(self, node):
        self.loop_depth += 1
        if self.loop_depth >= 3:
            self.add_finding(
                node,
                rule_id="PERF001",
                severity="MEDIUM",
                message=f"Deeply nested loop (nesting level: {self.loop_depth})",
                suggestion="Refactor using list comprehensions, itertools, or vectorization to improve O(N^3) complexity."
            )
        self.generic_visit(node)
        self.loop_depth -= 1

    def visit_While(self, node):
        self.loop_depth += 1
        if self.loop_depth >= 3:
            self.add_finding(
                node,
                rule_id="PERF001",
                severity="MEDIUM",
                message=f"Deeply nested loop (nesting level: {self.loop_depth})",
                suggestion="Refactor loop logic to avoid high polynomial algorithmic complexity."
            )
        self.generic_visit(node)
        self.loop_depth -= 1

    def visit_FunctionDef(self, node):
        # PERF004: Excessive line count
        lines = (node.end_lineno - node.lineno) if (hasattr(node, "end_lineno") and node.end_lineno) else 0
        if lines > 50:
            self.add_finding(
                node,
                rule_id="PERF004",
                severity="LOW",
                message=f"Function '{node.name}' exceeds 50 lines ({lines} lines)",
                suggestion="Break down large functions into smaller modular helper functions."
            )
        self.generic_visit(node)
