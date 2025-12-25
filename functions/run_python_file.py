import subprocess, os
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file relative to the working directory and returns its output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional list of arguments to pass to the Python file",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        file_path_abs = os.path.normpath(os.path.join(working_dir_abs, file_path))

        valid_target_dir = os.path.commonpath([working_dir_abs, file_path_abs]) == working_dir_abs
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(file_path_abs):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not file_path_abs.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", file_path_abs]

        if args:
            command.extend(args)

        result = subprocess.run(command, capture_output=True, text=True, cwd=working_dir_abs, timeout=30)

        # success case
        if result.returncode == 0:
            if result.stdout and result.stderr:
                return result.stderr + result.stdout
            elif result.stdout:
                return result.stdout
            elif result.stderr:
                return result.stderr
            else:
                return "No output produced"

        # error / weird case
        messages = []
        messages.append(f"Process exited with code {result.returncode}")
        if result.stdout:
            messages.append(f"STDOUT: {result.stdout}")
        if result.stderr:
            messages.append(f"STDERR: {result.stderr}")
        return "\n".join(messages)
    except Exception as e:
        return f"Error: executing Python file: {e}"