from http import client
from importlib.resources import contents
import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.call_function import call_function
from functions.get_files_info import schema_get_files_info
from functions.get_file_contents import schema_get_file_content
from functions.run_python import schema_run_python_file
from functions.write_file import schema_write_file 

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
Make sure any changes or additions you make are part of the actual codebase in the working directory.

Run any tests that exist in the codebase to verify your changes.
"""
available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file
    ]
)

def main():
    client = genai.Client(api_key=api_key)
    contents = sys.argv[1] if len(sys.argv) > 1 else print("Please provide input text as a command line argument.")
    if not contents:
        exit(1)

    messages = [
        types.Content(role="user", parts=[types.Part(text=contents)]),
    ]

    for _ in range(20):  # Limit to 20 iterations to avoid infinite loops
        try:
            response = client.models.generate_content(model="gemini-2.0-flash-001",
                                                    contents=messages,
                                                    config=types.GenerateContentConfig(tools=[available_functions],
                                                                                        system_instruction=system_prompt))  
            print("=== Response ===")
            print(response.text)

            candidates = response.candidates or []
            for candidate in candidates:
                messages.append(candidate.content)

            if "--verbose" in sys.argv:
                print("User prompt: " + contents)
                print("Prompt tokens: " + str(response.usage_metadata.prompt_token_count))
                print("Response tokens: " + str(response.usage_metadata.candidates_token_count))

            function_responses = []
            if not response.function_calls and response.text.strip() != "":
                print("No function calls or text in response, exiting.")
                break  # Exit if there are no more work to be done

            function_calls = response.function_calls or []
            for call in function_calls:
                function_response = call_function(call, verbose="--verbose" in sys.argv)
                print(f"-> {function_response.parts[0].function_response.response}")
                function_responses.append(function_response.parts[0].function_response.response)
            messages.append(types.Content(role="user", parts=[types.Part(text=str(function_responses))]))
        except Exception as e:
            print(f"Error occurred: {e}")

if __name__ == "__main__":
    main()
