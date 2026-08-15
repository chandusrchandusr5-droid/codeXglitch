import unittest
from codexglitch.analyzer import CodeAnalyzer, scan_code

class TestCodeXGlitchAnalyzer(unittest.TestCase):
    def setUp(self):
        self.analyzer = CodeAnalyzer()

    def test_security_eval_detection(self):
        code = "result = eval('1 + 1')"
        findings = self.analyzer.analyze_source(code)
        rule_ids = [f["rule_id"] for f in findings]
        self.assertIn("SEC001", rule_ids)

    def test_security_shell_true(self):
        code = "import subprocess\nsubprocess.call('ls', shell=True)"
        findings = self.analyzer.analyze_source(code)
        rule_ids = [f["rule_id"] for f in findings]
        self.assertIn("SEC002", rule_ids)

    def test_security_hardcoded_secret(self):
        code = 'api_key = "sk_live_1234567890abcdef"'
        findings = self.analyzer.analyze_source(code)
        rule_ids = [f["rule_id"] for f in findings]
        self.assertIn("SEC003", rule_ids)

    def test_logic_division_by_zero(self):
        code = "val = 10 / 0"
        findings = self.analyzer.analyze_source(code)
        rule_ids = [f["rule_id"] for f in findings]
        self.assertIn("LOG001", rule_ids)

    def test_logic_bare_except(self):
        code = "try:\n    pass\nexcept:\n    pass"
        findings = self.analyzer.analyze_source(code)
        rule_ids = [f["rule_id"] for f in findings]
        self.assertIn("LOG002", rule_ids)

    def test_performance_nested_loops(self):
        code = "for i in range(5):\n    for j in range(5):\n        for k in range(5):\n            pass"
        findings = self.analyzer.analyze_source(code)
        rule_ids = [f["rule_id"] for f in findings]
        self.assertIn("PERF001", rule_ids)

    def test_clean_code(self):
        code = "def add(a, b):\n    return a + b"
        findings = self.analyzer.analyze_source(code)
        self.assertEqual(len(findings), 0)

if __name__ == "__main__":
    unittest.main()
