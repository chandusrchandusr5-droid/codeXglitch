import argparse
import sys
import os
from .analyzer import CodeAnalyzer
from .reporter import print_terminal_report, print_json_report
from . import __version__

SAMPLE_CODE = '''# Sample file with intentional logic & security bugs for testing codeXglitch

import subprocess
import yaml

# Security Risk: Hardcoded secret key
api_key = "sk_live_99887766554433221100"

def execute_user_command(user_input):
    # Security Risk: eval usage
    result = eval(user_input)
    
    # Security Risk: subprocess with shell=True
    subprocess.call("ls " + user_input, shell=True)
    return result

def calculate_average(values):
    # Logic Bug: Division by zero literal
    avg = 100 / 0
    
    # Logic Bug: Redundant condition
    if True:
        print("Always true condition")

    # Logic Bug: Boolean comparison
    is_valid = True
    if is_valid == True:
        print("Redundant boolean comparison")

    # Logic Bug: Bare except
    try:
        data = yaml.load("name: test")
    except:
        print("Bare except swallowed exception")

    return avg

def nested_loop_example():
    # Performance Issue: 3-level nested loop
    for i in range(10):
        for j in range(10):
            for k in range(10):
                print(i, j, k)
'''

def main():
    parser = argparse.ArgumentParser(
        prog="codexglitch",
        description="codeXglitch — Offline Static Code Analysis Tool for Python."
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=".",
        help="File or directory path to analyze (default: current directory)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output findings in JSON format"
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Generate a sample test file and analyze it"
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"codeXglitch v{__version__}"
    )

    args = parser.parse_args()

    analyzer = CodeAnalyzer()

    if args.sample:
        sample_path = "sample_test.py"
        with open(sample_path, "w", encoding="utf-8") as f:
            f.write(SAMPLE_CODE)
        print(f"Generated sample file '{sample_path}' for analysis.\n")
        findings = analyzer.analyze_file(sample_path)
        if args.json:
            print_json_report(findings)
        else:
            print_terminal_report(findings, total_files=1)
        return

    target_path = args.target
    if os.path.isfile(target_path):
        findings = analyzer.analyze_file(target_path)
        total_files = 1
    elif os.path.isdir(target_path):
        findings = analyzer.analyze_directory(target_path)
        total_files = sum(len(files) for _, _, files in os.walk(target_path) for f in files if f.endswith(".py"))
    else:
        print(f"Error: Path '{target_path}' does not exist.")
        sys.exit(1)

    if args.json:
        print_json_report(findings)
    else:
        print_terminal_report(findings, total_files=total_files)

if __name__ == "__main__":
    main()
