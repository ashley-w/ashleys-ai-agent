import os
from google.genai import types


def get_files_info(working_directory, directory="."):
    # Construct the full path
    path = os.path.join(working_directory, directory)

    # Security check: ensure the path doesn't go outside the working directory
    abs_working_dir = os.path.abspath(working_directory)
    abs_path = os.path.abspath(path)

    if not abs_path.startswith(abs_working_dir):
        error_msg = f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        print(error_msg)
        return error_msg

    # Check if the path exists and is a directory
    if not os.path.exists(path):
        error_msg = f'Error: "{directory}" not found'
        print(error_msg)
        return error_msg

    if not os.path.isdir(path):
        error_msg = f'Error: "{directory}" is not a directory'
        print(error_msg)
        return error_msg

    # Get directory contents
    contents = os.listdir(path)

    # Determine display name for the directory
    display_name = "current directory" if directory == "." else f"{directory} directory"

    # Print results
    print(f"Result for {display_name}:")
    print("\n".join(f"- {item}: file_size={os.path.getsize(os.path.join(path, item))} bytes, is_dir={os.path.isdir(os.path.join(path, item))}" for item in contents))


# Schema declaration for the get_files_info function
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
        },
    ),
)
