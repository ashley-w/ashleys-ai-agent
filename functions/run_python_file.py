"""
This function can execute a Python file in a specified working directory.
"""
import os
import subprocess
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    """
    Execute a Python file with the given arguments.

    Args:
        working_directory: The permitted working directory
        file_path: Path to the Python file to execute
        args: List of additional arguments to pass to the Python file

    Returns:
        String containing the execution results or error message
    """

    # Convert working directory to absolute path if it's relative
    abs_working_directory = os.path.abspath(working_directory)

    # Check if file_path is outside the working directory
    full_file_path = os.path.join(abs_working_directory, file_path)
    try:
        # Normalize paths to handle .. and other relative components
        normalized_working_dir = os.path.normpath(abs_working_directory)
        normalized_file_path = os.path.normpath(os.path.abspath(full_file_path))

        if not normalized_file_path.startswith(normalized_working_dir + os.sep) and normalized_file_path != normalized_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    except Exception:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    # Check if file exists
    if not os.path.exists(full_file_path):
        return f'Error: File "{file_path}" not found.'

    # Check if file is a Python file
    if not file_path.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        # Execute the Python file
        cmd = [sys.executable, full_file_path] + args
        completed_process = subprocess.run(
            cmd,
            cwd=abs_working_directory,
            capture_output=True,
            text=True,
            timeout=30
        )

        # Format the output
        output_lines = []

        if completed_process.stdout:
            output_lines.append(f"STDOUT: {completed_process.stdout}")

        if completed_process.stderr:
            output_lines.append(f"STDERR: {completed_process.stderr}")

        if completed_process.returncode != 0:
            output_lines.append(f"Process exited with code {completed_process.returncode}")

        return "\n".join(output_lines) if output_lines else "Process completed successfully with no output"

    except subprocess.TimeoutExpired:
        return "Error: Process timed out after 30 seconds"
    except Exception as e:
        return f"Error: {str(e)}"


# Schema declaration for the run_python_file function
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional arguments, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of arguments to pass to the Python file.",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
        required=["file_path"],
    ),
)