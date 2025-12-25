import os, argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from fakeusage import FakeUsage, FakeResponse
from prompt import system_prompt
from call_function import available_functions
from functions.call_function import call_function
from config import USE_FAKE, MAX_GENERATE_CONTENT

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
    
    for n in range(MAX_GENERATE_CONTENT):
        try:
            result = generate_content(client, messages, args.verbose)
            if result:
                print("Final Response:")
                print(result)
                break
        except Exception as e:
            print(f"Error during content generation: {e}")
            break

def generate_content(client, messages, verbose):
    if USE_FAKE:
        response = FakeResponse("This is a fake response for testing.")
    else:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt
            ),
        )
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

    if not response.usage_metadata:
        raise RuntimeError("Gemini API response appears to be malformed")

    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)
    
    if not response.function_calls:
        print("Response:")
        print(response.text)
        return response.text

    result_list = []
    for function_call in response.function_calls:
        try:
            function_call_result = call_function(function_call, verbose)
            result_list.append(function_call_result.parts[0])
            print(f"-> {function_call_result.parts[0].function_response.response}")
        except Exception as e:
            print(f"Error calling function {function_call.name}: {e}")
    messages.append(
        types.Content(
            role="user",
            parts=result_list,
        )
    )

if __name__ == "__main__":
    main()
