import os
import sys
from google.genai import types


def get_files_info(working_directory, directory=None, recursive=False):
    """
    Returns structured information about files in the given directory.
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
    """
    filepath = os.path.join(working_directory, filename)

    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"{filepath} not found")

    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


# ✅ Function schemas for Gemini tool use
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
            "recursive": types.Schema(
                type=types.Type.BOOLEAN,
                description="Whether to calculate sizes of subdirectories recursively.",
            ),
        },
    ),
)

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the text content of a file inside the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filename": types.Schema(
                type=types.Type.STRING,
                description="The name of the file to read, relative to the working directory.",
            ),
        },
        required=["filename"],
    ),
)
