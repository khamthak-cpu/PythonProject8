import os
from google.genai import types

MAX_CHARS = 10000


def get_file_content(working_directory, filename):
    """
    Safely read up to MAX_CHARS characters of a file within a working directory.
    Appends a notice if content was truncated.

    Args:
        working_directory (str): Base directory to restrict file access.
        filename (str): Path to the file, relative to working_directory.

    Returns:
        str: File content (up to MAX_CHARS characters) or an error message.
    """
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, filename))

    # ✅ Safer path check
    try:
        if os.path.commonpath([abs_working_dir, abs_file_path]) != abs_working_dir:
            return f'Error: "{filename}" is outside the working directory.'
    except ValueError:
        return f'Error: "{filename}" is outside the working directory.'

    if not os.path.isfile(abs_file_path):
        return f'Error: File "{filename}" does not exist.'

    try:
        with open(abs_file_path, "r", encoding="utf-8", errors="replace") as f:
            file_content = f.read(MAX_CHARS)
            # Add truncation notice if file is longer than MAX_CHARS
            if os.path.getsize(abs_file_path) > MAX_CHARS:
                file_content += f'\n[...file "{filename}" truncated at {MAX_CHARS} characters]'
            return file_content
    except Exception as e:
        return f"Error reading file '{filename}': {e}"


# ✅ Schema must be at the module level
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets the contents of the given file as string, constrained to the working directory.",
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
