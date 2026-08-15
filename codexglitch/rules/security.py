import ast
import re

SECRET_PATTERNS = [
    (re.compile(r"(?i)(api[_-]?key|secret[_-]?key|auth[_-]?token|password|passwd|private[_-]?key)"), 
     r"^[A-Za-z0-9_\-]{8,}$")
]

class SecurityRules(ast.NodeVisitor):
    def __init__(self, filename="<unknown>"):
        self.filename = filename
        self.findings = []

    def add_finding(self, node, rule_id, severity, message, suggestion):
        self.findings.append({
            "filename": self.filename,
            "line": getattr(node, "lineno", 1),
            "column": getattr(node, "col_offset", 0),
            "category": "SECURITY",
            "rule_id": rule_id,
            "severity": severity,
            "message": message,
            "suggestion": suggestion
        })

    def visit_Call(self, node):
        # SEC001: eval / exec call
        if isinstance(node.func, ast.Name):
            if node.func.id in ("eval", "exec"):
                self.add_finding(
                    node,
                    rule_id="SEC001",
                    severity="HIGH",
                    message=f"Use of dangerous function '{node.func.id}()'",
                    suggestion="Avoid eval/exec as they execute arbitrary code. Use ast.literal_eval or safe parsers."
                )

        # SEC002: subprocess with shell=True
        if isinstance(node.func, ast.Attribute) and node.func.attr in ("call", "Popen", "run"):
            for keyword in node.keywords:
                if keyword.arg == "shell" and isinstance(keyword.value, ast.Constant) and keyword.value.value is True:
                    self.add_finding(
                        node,
                        rule_id="SEC002",
                        severity="HIGH",
                        message="Subprocess invoked with shell=True",
                        suggestion="Pass arguments as a list and set shell=False to prevent command injection."
                    )

        # SEC004: Insecure tempfile.mktemp()
        if isinstance(node.func, ast.Attribute) and node.func.attr == "mktemp":
            self.add_finding(
                node,
                rule_id="SEC004",
                severity="MEDIUM",
                message="Insecure tempfile function 'mktemp()' used",
                suggestion="Use tempfile.NamedTemporaryFile() or tempfile.mkstemp() instead."
            )

        # SEC005: Unsafe yaml.load()
        if isinstance(node.func, ast.Attribute) and node.func.attr == "load":
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "yaml":
                has_loader = any(kw.arg == "Loader" for kw in node.keywords)
                if not has_loader and len(node.args) < 2:
                    self.add_finding(
                        node,
                        rule_id="SEC005",
                        severity="HIGH",
                        message="Unsafe PyYAML load() without Loader specification",
                        suggestion="Use yaml.safe_load() or specify Loader=yaml.SafeLoader."
                    )

        self.generic_visit(node)

    def visit_Assign(self, node):
        # SEC003: Hardcoded secret detection
        for target in node.targets:
            if isinstance(target, ast.Name):
                var_name = target.id
                if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                    val = node.value.value
                    for name_pattern, val_pattern in SECRET_PATTERNS:
                        if name_pattern.search(var_name) and len(val) >= 6:
                            self.add_finding(
                                node,
                                rule_id="SEC003",
                                severity="HIGH",
                                message=f"Potential hardcoded secret assigned to '{var_name}'",
                                suggestion="Move credentials to environment variables or an external secret manager."
                            )
                            break
        self.generic_visit(node)
