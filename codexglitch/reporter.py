import json
import sys
from typing import List, Dict, Any

# Ensure stdout handles UTF-8 on Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

USE_COLOR = hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

def colorize(text: str, color_code: str) -> str:
    if not USE_COLOR:
        return text
    return f"\033[{color_code}m{text}\033[0m"

SEVERITY_COLORS = {
    "CRITICAL": "1;31",  # Bold Red
    "HIGH": "31",        # Red
    "MEDIUM": "33",      # Yellow
    "LOW": "36",         # Cyan
}

def print_terminal_report(findings: List[Dict[str, Any]], total_files: int = 1):
    print("\n" + "=" * 60)
    print("      codeXglitch Static Analysis Report")
    print("=" * 60 + "\n")

    if not findings:
        print(colorize("No issues or vulnerabilities detected! Code looks clean.", "1;32"))
        print("\n" + "=" * 60)
        return

    high_count = sum(1 for f in findings if f["severity"] in ("HIGH", "CRITICAL"))
    medium_count = sum(1 for f in findings if f["severity"] == "MEDIUM")
    low_count = sum(1 for f in findings if f["severity"] == "LOW")

    for f in findings:
        sev = f["severity"]
        color = SEVERITY_COLORS.get(sev, "0")
        sev_tag = colorize(f"[{sev}]", color)
        rule_tag = colorize(f"[{f['rule_id']}]", "1;30")
        cat_tag = f"[{f['category']}]"

        location = f"{f['filename']}:{f['line']}:{f['column']}"
        print(f" {sev_tag} {rule_tag} {cat_tag} {colorize(location, '1')}")
        print(f"   --> {f['message']}")
        print(f"   * Suggestion: {f['suggestion']}\n")

    print("-" * 60)
    print(f" Summary: {len(findings)} issue(s) found across {total_files} file(s).")
    print(f"   • High/Critical: {colorize(str(high_count), '31' if high_count else '0')}")
    print(f"   • Medium       : {colorize(str(medium_count), '33' if medium_count else '0')}")
    print(f"   • Low          : {colorize(str(low_count), '36' if low_count else '0')}")
    print("=" * 60 + "\n")

def print_json_report(findings: List[Dict[str, Any]]):
    print(json.dumps(findings, indent=2))
