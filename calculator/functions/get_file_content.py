import os

MAX_CHARS = 10000

def get_file_content(working_directory, file_path):
    """
    Safely read up to MAX_CHARS characters of a file within a working directory.
    Appends a notice if content was truncated.

    Args:
        working_directory (str): Base directory to restrict file access.
        file_path (str): Path to the file, relative to working_directory.

    Returns:
        str: File content (up to MAX_CHARS characters) or an error message.
    """
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

    # ✅ Safer check than startswith
    try:
        if os.path.commonpath([abs_working_dir, abs_file_path]) != abs_working_dir:
            return f'Error: "{file_path}" is outside the working directory.'
    except ValueError:
        return f'Error: "{file_path}" is outside the working directory.'

    if not os.path.isfile(abs_file_path):
        return f'Error: File \"{file_path}\" does not exist.'

    try:
        with open(abs_file_path, "r", encoding="utf-8", errors="replace") as f:
            file_content = f.read(MAX_CHARS)
            # Add truncation notice if file is longer than MAX_CHARS
            if os.path.getsize(abs_file_path) > MAX_CHARS:
                file_content += f'\n[...file \"{file_path}\" truncated at {MAX_CHARS} characters]'
            return file_content
    except Exception as e:
        return f"Error reading file '{file_path}': {e}"
