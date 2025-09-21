import os
import sys


def get_files_info(working_directory, directory=None, recursive=False):
    """
    Returns structured information about files in the given directory.

    Args:
        working_directory (str): The base working directory.
        directory (str, optional): A relative or absolute path to inspect.
        recursive (bool): If True, compute total size of directories recursively.

    Returns:
        list[dict] | str: List of file info dictionaries, or error string.
    """
    abs_working_dir = os.path.abspath(working_directory)

    if directory is None:
        directory = working_directory

    if os.path.isabs(directory):
        abs_directory = os.path.abspath(directory)
    else:
        abs_directory = os.path.abspath(os.path.join(working_directory, directory))

    if not abs_directory.startswith(abs_working_dir):
        return f'error: "{directory}" is not inside "{working_directory}"'

    try:
        contents = sorted(os.listdir(abs_directory))
    except FileNotFoundError:
        return f'error: "{directory}" does not exist'
    except PermissionError:
        return f'error: permission denied for "{directory}"'

    results = []

    def get_dir_size(path):
        total = 0
        for root, dirs, files in os.walk(path):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(root, f))
                except OSError:
                    continue
        return total

    for content in contents:
        content_path = os.path.join(abs_directory, content)
        is_dir = os.path.isdir(content_path)
        try:
            if is_dir and recursive:
                size = get_dir_size(content_path)
            elif not is_dir:
                size = os.path.getsize(content_path)
            else:
                size = None
        except OSError:
            size = None

        results.append({
            "name": content,
            "is_dir": is_dir,
            "size": size,
        })

    return results if results else []


def pretty_print_files_info(files_info):
    """
    Pretty prints the structured output from get_files_info.
    """
    if isinstance(files_info, str):
        return files_info
    if not files_info:
        return "No files found."

    lines = []
    for f in files_info:
        size_str = f"{f['size']} bytes" if f['size'] is not None else "N/A"
        lines.append(f"- {f['name']}: file-size={size_str}, is_dir={f['is_dir']}")
    return "\n".join(lines)


def get_file_content(working_directory, filename):
    """
    Reads and returns the content of a given file.

    Args:
        working_directory (str): Base directory
        filename (str): File name inside that directory

    Returns:
        str: File content
    """
    filepath = os.path.join(working_directory, filename)

    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"{filepath} not found")

    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


# ✅ Allow standalone debugging with arguments
if __name__ == "__main__":
    recursive_flag = False
    args = sys.argv[1:]

    if "--recursive" in args:
        recursive_flag = True
        args.remove("--recursive")

    if len(args) == 0:
        working_dir = "."
        sub_dir = None
    elif len(args) == 1:
        working_dir = args[0]
        sub_dir = None
    else:
        working_dir = args[0]
        sub_dir = args[1]

    print(f"Listing files in: {os.path.abspath(sub_dir or working_dir)}\n")
    files_info = get_files_info(working_dir, sub_dir, recursive=recursive_flag)
    print(pretty_print_files_info(files_info))

    # 👇 Extra test: show lorem.txt if it exists
    lorem_path = os.path.join(working_dir, "lorem.txt")
    if os.path.exists(lorem_path):
        print("\n=== Content of lorem.txt ===")
        print(get_file_content(working_dir, "lorem.txt")[:500])
