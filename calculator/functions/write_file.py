import os


def write_file(working_directory, file_path, content, overwrite=False):
    """
    Safely write content to a file inside the working directory.
    Creates parent directories if needed.

    Args:
        working_directory (str): Base directory to restrict file access.
        file_path (str): Relative path to the file inside working_directory.
        content (str): Content to write.
        overwrite (bool): If False, do not overwrite existing files.

    Returns:
        str: Success or error message.
    """
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

    # Safety: ensure file is inside working_directory
    try:
        if os.path.commonpath([abs_working_dir, abs_file_path]) != abs_working_dir:
            return f'Error: "{file_path}" is outside the working directory.'
    except ValueError:
        return f'Error: "{file_path}" is outside the working directory.'

    # Check if file already exists
    if os.path.exists(abs_file_path) and not overwrite:
        return f'Error: File "{file_path}" already exists. Set overwrite=True to replace it.'

    # Ensure parent directory exists
    parent_dir = os.path.dirname(abs_file_path)
    if not os.path.exists(parent_dir):
        try:
            os.makedirs(parent_dir, exist_ok=True)
        except Exception as e:
            return f"Could not create parent dirs: {parent_dir} = {e}"

    # Write content
    try:
        with open(abs_file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f"Failed to write to file: {file_path}, {e}"
