from functions.get_files_info import get_files_info, pretty_print_files_info


def run_tests():
    print("=== Test 1: Current directory ===")
    files_info = get_files_info(".")
    print(pretty_print_files_info(files_info))
    print("\n")

    print("=== Test 2: Current directory (recursive folder sizes) ===")
    files_info_recursive = get_files_info(".", recursive=True)
    print(pretty_print_files_info(files_info_recursive))
    print("\n")

    print("=== Test 3: Specific subdirectory ('pkg') ===")
    files_info_pkg = get_files_info(".", "pkg", recursive=True)
    print(pretty_print_files_info(files_info_pkg))
    print("\n")

if __name__ == "__main__":
    run_tests()
