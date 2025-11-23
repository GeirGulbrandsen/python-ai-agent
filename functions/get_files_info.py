import os
from traceback import print_tb
from google.genai import types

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

def get_files_info(working_directory, directory="."):
    working_directory = os.path.abspath(working_directory)
    target_directory = os.path.abspath(os.path.join(working_directory, directory))
    dir_info = ""

    # ensure target is inside working_directory
    if os.path.commonpath([working_directory, target_directory]) != working_directory:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(target_directory):
        return f'Error: "{directory}" is not a directory'

    for entry in os.listdir(target_directory):
        entry_path = os.path.join(target_directory, entry)
        is_dir = os.path.isdir(entry_path)
        try:
            size = os.path.getsize(entry_path) if not is_dir else 0
        except OSError:
            size = 0
        dir_info += f"- {entry}: file_size={size} bytes, is_dir={is_dir}\n"

    return dir_info
