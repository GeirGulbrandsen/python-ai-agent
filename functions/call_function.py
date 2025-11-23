
from google.genai import types
from functions.get_file_contents import get_file_content
from functions.run_python import run_python_file
from functions.write_file import write_file
from functions.get_files_info import get_files_info


def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    function_args = dict(function_call_part.args)

    if verbose:
        print(f"Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    function_args["working_directory"] = "./calculator"

    if function_name == "get_file_content":
        function_response = get_file_content(**function_args)
    elif function_name == "get_files_info":
        function_response = get_files_info(**function_args)
    elif function_name == "run_python_file":
        function_response = run_python_file(**function_args)
    elif function_name == "write_file":
        function_response = write_file(**function_args)
    else:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )
    
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_response},
            )
        ],
    )
