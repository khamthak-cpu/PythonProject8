import os
import pytest

from calculator.functions.get_file_content import get_file_content
from calculator.functions.get_files_info import get_files_info, pretty_print_files_info
from calculator.functions.write_file import write_file
from functions.run_python_file import run_python_file

# Use absolute path so script runs from anywhere
BASE_DIR = os.path.dirname(__file__)
WORKING_DIR = os.path.join(BASE_DIR, "calculator")


def main():
    working_dir = "calculator"
    print(run_python_file(working_dir, "main.py",["3+5"]))


def safe_print_content(working_dir, relpath):
    """Helper to print file content safely with truncation."""
    print(f"--- {relpath} ---")
    result = get_file_content(working_dir, relpath)
    if isinstance(result, str):
        print(result[:500] + ("... [truncated]" if len(result) > 500 else ""))
    else:
        print(result)
    print()
    return result


def run_tests():
    print("=== Debug Info ===")
    print("Current working directory:", os.getcwd())
    print("Resolved WORKING_DIR:", WORKING_DIR)
    print()

    # Test 1: list calculator directory
    print("=== Test 1: Calculator directory listing ===")
    print(pretty_print_files_info(get_files_info(WORKING_DIR)))

    for rel in ["pkg/calculator.py", "bin/cat", "main.py", "pkg/notexists.py"]:
        try:
            safe_print_content(WORKING_DIR, rel)
        except Exception as e:
            print(f"Skipped {rel}: {e}")

    # Test writing files
    print("=== Test 1b: Writing files ===")
    print(write_file(WORKING_DIR, "lorem.txt", "wait, this isn't lorem ipsum"))
    print(write_file(WORKING_DIR, "pkg/morelorem.txt", "lorem ipsum dolor sit amet"))
    print(write_file(WORKING_DIR, "tem/temp.txt", "this should not be allowed"))
    print(write_file(WORKING_DIR, "pkg2/temp.txt", "this should be allowed"))
    print()

    # Test 2: recursive listing
    print("=== Test 2: Calculator recursive listing ===")
    print(pretty_print_files_info(get_files_info(WORKING_DIR, recursive=True)))
    print()

    # Test 3: pkg subdir
    print("=== Test 3: pkg subdir ===")
    print(pretty_print_files_info(get_files_info(WORKING_DIR, "pkg", recursive=True)))
    print()

    # Test 4: lorem.txt content
    print("=== Test 4: Content of lorem.txt ===")
    safe_print_content(WORKING_DIR, "lorem.txt")

    # Test 5: run_python_file
    print("=== Test 5: Run main.py ===")
    print(run_python_file(WORKING_DIR, "main.py"))
    print()


# -------------------------
# Pytest-Compatible Tests
# -------------------------

def test_directory_listing():
    info = get_files_info(WORKING_DIR)
    assert isinstance(info, list)
    assert any("pkg" in f["path"] for f in info)


def test_file_read_and_write():
    ok = write_file(WORKING_DIR, "pytest_test.txt", "pytest content")
    assert ok
    content = get_file_content(WORKING_DIR, "pytest_test.txt")
    assert isinstance(content, str)
    assert "pytest content" in content


def test_disallowed_write():
    result = write_file(WORKING_DIR, "../outside.txt", "nope")
    assert result is False or result is None


def test_run_python_file():
    result = run_python_file(WORKING_DIR, "main.py")
    assert isinstance(result, str)


if __name__ == "__main__":
    run_tests()
