import ast

class LogicRules(ast.NodeVisitor):
    def __init__(self, filename="<unknown>"):
        self.filename = filename
        self.findings = []

    def add_finding(self, node, rule_id, severity, message, suggestion):
        self.findings.append({
            "filename": self.filename,
            "line": getattr(node, "lineno", 1),
            "column": getattr(node, "col_offset", 0),
            "category": "LOGIC",
            "rule_id": rule_id,
            "severity": severity,
            "message": message,
            "suggestion": suggestion
        })

    def visit_BinOp(self, node):
        # LOG001: Division by zero literal
        if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)):
            if isinstance(node.right, ast.Constant) and node.right.value == 0:
                self.add_finding(
                    node,
                    rule_id="LOG001",
                    severity="HIGH",
                    message="Division or modulo by literal zero",
                    suggestion="Ensure denominator is non-zero before performing division."
                )
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        # LOG002: Bare except clause
        if node.type is None:
            self.add_finding(
                node,
                rule_id="LOG002",
                severity="MEDIUM",
                message="Bare 'except:' clause catches all exceptions including system signals",
                suggestion="Specify explicit exception classes like 'except Exception:' or 'except ValueError:'."
            )
        self.generic_visit(node)

    def visit_If(self, node):
        # LOG003: Always-true / redundant conditions
        if isinstance(node.test, ast.Constant):
            val = node.test.value
            if val is True:
                self.add_finding(
                    node,
                    rule_id="LOG003",
                    severity="LOW",
                    message="Redundant 'if True:' condition detected",
                    suggestion="Remove the constant condition or replace with dynamic logic."
                )
            elif val is False:
                self.add_finding(
                    node,
                    rule_id="LOG003",
                    severity="MEDIUM",
                    message="Unreachable 'if False:' block detected",
                    suggestion="Remove dead code branch."
                )

        # LOG004: Comparison to boolean literal (e.g. x == True)
        if isinstance(node.test, ast.Compare):
            for comparator in node.test.comparators:
                if isinstance(comparator, ast.Constant) and isinstance(comparator.value, bool):
                    self.add_finding(
                        node,
                        rule_id="LOG004",
                        severity="LOW",
                        message="Comparison against boolean literal (e.g. x == True)",
                        suggestion="Simplify to 'if x:' or 'if not x:'."
                    )

        self.generic_visit(node)

    def visit_Try(self, node):
        # LOG005: Return in finally block
        for stmt in node.finalbody:
            if isinstance(stmt, ast.Return):
                self.add_finding(
                    stmt,
                    rule_id="LOG005",
                    severity="HIGH",
                    message="Return statement inside 'finally:' block swallows prior exceptions",
                    suggestion="Move return statement out of the finally block."
                )
        self.generic_visit(node)
