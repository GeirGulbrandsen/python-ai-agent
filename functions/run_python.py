import subprocess
import os
import time
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file within the working directory and returns its output.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the Python file to execute, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="A list of command line arguments to pass to the Python file.",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):

    # Construct the full path to the Python file
    working_directory = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(working_directory, file_path))
    if os.path.commonpath([working_directory, full_path]) != working_directory:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(full_path):
        return f'Error: File "{file_path}" not found.'

    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    # Prepare the command to run the Python file
    command = ["python3", full_path] + args

    try:
        # Run the command and capture the output; don't raise on non-zero so we can return captured output
        result = subprocess.run(command, capture_output=True, text=True, check=False, timeout=30)
        stdout = result.stdout or ""
        stderr = result.stderr or ""

        if stdout.strip() == "" and stderr.strip() == "":
            return "No output produced."

        parts = []
        if stdout.strip() != "":
            parts.append("STDOUT:\n" + stdout)
        if stderr.strip() != "":
            parts.append("STDERR:\n" + stderr)

        output = "\n".join(parts)
        if result.returncode != 0:
            output = f"Process exited with code {result.returncode}\n" + output

        return output
    except subprocess.TimeoutExpired as e:
        return f"Error: executing Python file: timeout after {e.timeout} seconds"
    except OSError as e:
        return f"Error: executing Python file: {e}"