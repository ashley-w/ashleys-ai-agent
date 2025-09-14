"""
This function can get the contents of a file.
Again, we'll just return the file contents as a string, or perhaps
an error string if something went wrong.
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import MAX_FILE_CONTENT_LENGTH
from google.genai import types

def get_file_content(working_directory, file_path):

    """
    If the file_path is outside the working_directory, return a string with an error:
    f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    If the file_path is not a file, again, return an error string:
    f'Error: File not found or is not a regular file: "{file_path}"'

    Read the file and return its contents as a string.
    1. If the file is longer than 10000 characters, truncate it to 10000 characters and
    append this message to the end [...File "{file_path}" truncated at 10000 characters].
    Instead of hard-coding the 10000 character limit, I stored it in a config.py file.

    2. If any errors are raised by the standard library functions, catch them and instead
    return a string describing the error. Always prefix errors with "Error:".
    """

    try:
        with open(os.path.join(working_directory, file_path), 'r') as file:
            content = file.read()
            if len(content) > MAX_FILE_CONTENT_LENGTH:
                content = content[:MAX_FILE_CONTENT_LENGTH] + f'...File "{file_path}" truncated at {MAX_FILE_CONTENT_LENGTH} characters'
            return content
    except FileNotFoundError:
        return f'Error: File not found or is not a regular file: "{file_path}"'
    except PermissionError:
        return f'Error: Permission denied to read file: "{file_path}"'
    except Exception as e:
        return f'Error: {str(e)}'


# Schema declaration for the get_file_content function
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads and returns the contents of a specified file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read, relative to the working directory.",
            ),
        },
        required=["file_path"],
    ),
)
