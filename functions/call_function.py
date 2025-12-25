from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file
from google.genai import types

def call_function(function_call, verbose=False):
    function_dict = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "write_file": write_file,
        "run_python_file": run_python_file,
    }
    function_call_args = function_call.args if function_call.args else {}
    function_call_args["working_directory"] = "./calculator"
    if verbose:
        print(f"Calling function: {function_call.name}({function_call_args})")
    else:
        print(f" - Calling function: {function_call.name}")
    
    if not function_call.name in function_dict:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call.name,
                    response={"error": f"Unknown function: {function_call.name}"},
                )
            ],
        )
    function_result = function_dict[function_call.name](**function_call_args)
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call.name,
                response={"result": function_result},
            )
        ],
    )