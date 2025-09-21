import sys
import subprocess
import os
from google.genai import types


def run_python_file(working_directory, filename: str, args=None):
    """
    Executes a Python file inside the working directory with optional CLI arguments.
    Returns combined stdout/stderr output.
    """
    if args is None:
        args = []

    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, filename))

    # Security: ensure file is inside working dir
    if not abs_file_path.startswith(abs_working_dir):
        return f'Error: "{filename}" is not in the working dir'
    if not os.path.isfile(abs_file_path):
        return f'Error: "{filename}" is not a file'
    if not filename.endswith(".py"):
        return f'Error: "{filename}" is not a Python file.'

    try:
        output = subprocess.run(
            [sys.executable, abs_file_path, *args],  # ✅ use current Python + pass args
            timeout=30,
            capture_output=True,
            text=True,
            cwd=abs_working_dir,
        )

        # Build output summary
        if output.stdout == "" and output.stderr == "":
            return "No output produced."

        final_string = f"""
STDOUT:
{output.stdout}

STDERR:
{output.stderr}
"""

        if output.returncode != 0:
            final_string += f"\nProcess exited with code {output.returncode}"

        return final_string.strip()

    except Exception as e:
        return f"Error executing python file: {e}"


# ✅ Schema must be top-level
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a Python file inside the working directory using the current interpreter. Accepts optional CLI args.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "filename": types.Schema(
                type=types.Type.STRING,
                description="The Python file to run, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of CLI arguments to pass to the Python file.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
        required=["filename"],
    ),
)
