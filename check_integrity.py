#!/usr/bin/env python3
"""Nota Bot - Comprehensive Integrity Check (V3.0)"""

import sys
from pathlib import Path
import ast
import traceback

def check_python_syntax(file_path: Path) -> tuple[bool, str]:
    """Check if a Python file has valid syntax."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            ast.parse(f.read(), filename=str(file_path))
        return True, "[OK]"
    except SyntaxError as e:
        return False, f"[ERROR] Syntax: {e.msg} (Line {e.lineno})"
    except Exception as e:
        return False, f"[ERROR] {str(e)[:80]}"

def main():
    root = Path(__file__).parent
    print("\n" + "="*60)
    print("NOTA BOT v3.0 - INTEGRITY CHECK")
    print("="*60 + "\n")

    # Check .env
    print("Configuration Check")
    print("-" * 60)
    env_exists = (root / ".env").exists()
    print(f"[{'OK' if env_exists else 'FAIL'}] .env file exists")
    
    if env_exists:
        with open(root / ".env") as f:
            env_content = f.read()
            has_token = "DISCORD_TOKEN" in env_content
            print(f"[{'OK' if has_token else 'WARN'}] DISCORD_TOKEN configured")

    # Check Python files
    print("\nPython Syntax Check")
    print("-" * 60)
    
    # Only check bot files, not venv
    python_files = []
    for py_file in (root / "bot").glob("**/*.py"):
        python_files.append(py_file)
    python_files.append(root / "main.py")
    
    errors = []
    for py_file in sorted(python_files):
        valid, msg = check_python_syntax(py_file)
        rel_path = py_file.relative_to(root)
        print(f"{msg} {rel_path}")
        if not valid:
            errors.append((rel_path, msg))

    if errors:
        print(f"\n[FAIL] Found {len(errors)} syntax errors!")
        return 1

    # Check imports
    print("\nImport Check")
    print("-" * 60)
    sys.path.insert(0, str(root))
    
    core_modules = [
        "bot.core",
        "bot.database",
        "bot.embeds",
        "bot.ui_views",
        "bot.i18n",
        "bot.openai_client",
        "bot.checks",
        "bot.logutil",
        "bot.modules_util",
    ]
    
    import_errors = []
    for module in core_modules:
        try:
            __import__(module)
            print(f"[OK] {module}")
        except Exception as e:
            print(f"[ERROR] {module}: {str(e)[:60]}")
            import_errors.append((module, str(e)))

    if import_errors:
        print(f"\n[FAIL] Found {len(import_errors)} import errors!")
        return 1

    # File structure
    print("\nFile Structure")
    print("-" * 60)
    
    checks = [
        ("main.py", "Entry point"),
        (".env", "Configuration (must be created)"),
        ("requirements.txt", "Dependencies"),
        ("CONFIG_SETUP.md", "Setup guide"),
        ("bot/__init__.py", "Bot package"),
        ("bot/cogs/__init__.py", "Cogs package"),
        ("data/", "Data directory (created at runtime)"),
    ]
    
    for item, desc in checks:
        path = root / item
        exists = path.exists()
        status = "OK" if exists else "WARN" if "runtime" in desc else "FAIL"
        print(f"[{status}] {item:<30} {desc}")

    print("\n" + "="*60)
    print("INTEGRITY CHECK COMPLETE")
    print("="*60)
    print("""\nNext Steps:

1. Configure .env file (run CONFIG_SETUP.md)
2. Run: python main.py
   
Quick start:
  - Windows: START_BOT.bat
  - Linux/Mac: bash start_bot.sh
    """)

    return 0

if __name__ == "__main__":
    sys.exit(main())
