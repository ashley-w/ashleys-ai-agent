import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python_file import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file


# load the environment variables from the .env file using the dotenv library
load_dotenv()
# read the api key from the environment variables
api_key = os.environ.get("GEMINI_API_KEY")


def call_function(function_call_part, verbose=False):
    """
    Handle the abstract task of calling one of our four functions.

    Args:
        function_call_part: A types.FunctionCall with .name and .args properties
        verbose: If True, print detailed function call info

    Returns:
        types.Content with the function result or error
    """
    # Create mapping of function names to actual functions
    function_map = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
    }

    function_name = function_call_part.name
    function_args = dict(function_call_part.args) if function_call_part.args else {}

    # Print function call info
    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")

    # Check if function exists
    if function_name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    # Add working directory to args (LLM doesn't control this)
    function_args["working_directory"] = "./calculator"

    try:
        # Call the function with the provided arguments
        function_result = function_map[function_name](**function_args)

        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"result": function_result},
                )
            ],
        )
    except Exception as e:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Function execution failed: {str(e)}"},
                )
            ],
        )

def generate_content(client, messages, available_functions, system_prompt, verbose=False):
    """
    Generate content and handle tool use in a conversation loop.

    Args:
        client: The Gemini client
        messages: List of conversation messages
        available_functions: Tool configuration
        system_prompt: System instruction
        verbose: Whether to print verbose output

    Returns:
        Final response text when conversation is complete
    """
    max_iterations = 20
    iteration = 0

    while iteration < max_iterations:
        iteration += 1

        try:
            # Generate response with current conversation history
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt
                ),
            )

            # Add the model's response to conversation
            for candidate in response.candidates:
                messages.append(candidate.content)

            # Check if this response has function calls to execute
            has_function_calls = False
            function_responses = []

            for part in response.candidates[0].content.parts:
                if hasattr(part, 'function_call') and part.function_call:
                    has_function_calls = True
                    function_call_part = part.function_call
                    function_call_result = call_function(function_call_part, verbose)
                    function_responses.append(function_call_result.parts[0])

            # If there were function calls, add their results to the conversation
            if has_function_calls:
                function_response_content = types.Content(
                    role="user",
                    parts=function_responses
                )
                messages.append(function_response_content)
                # Continue the loop to let the model respond to the function results
                continue

            # If we get here, the model provided a final text response
            if response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if hasattr(part, 'text') and part.text:
                        return part.text

            # If no text response, continue loop
            continue

        except Exception as e:
            print(f"Error in iteration {iteration}: {str(e)}")
            break

    return f"Maximum iterations ({max_iterations}) reached without completion."


def main():
    print("Hello from ashleys-ai-agent!")

    # Create system prompt with function calling instructions
    system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.

When you have completed all necessary function calls and have the information needed to answer the user's question, provide a clear final response.
"""

    # Create available functions tool
    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ]
    )

    # Check for verbose first
    verbose = "--verbose" in sys.argv
    if verbose:
        sys.argv.remove("--verbose")

    if len(sys.argv) > 1:
            # Use the command line argument as the prompt
            user_prompt = " ".join(sys.argv[1:])  # Join all arguments after the script name
    else:
        print("Error: Please provide a prompt as a command line argument.")
        sys.exit(1)

    # import the genai library and use the API key to create a new instance of a Gemini client
    client = genai.Client(api_key=api_key)

    # Create messages with the user prompt
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    # Generate content using the new conversation loop
    final_response = generate_content(client, messages, available_functions, system_prompt, verbose)

    print("Final response:")
    print(final_response)


if __name__ == "__main__":
    main()
