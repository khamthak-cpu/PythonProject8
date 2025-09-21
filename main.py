import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file
from call_function import call_function


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        print("❌ Missing GEMINI_API_KEY in environment.")
        return

    client = genai.Client(api_key=api_key)

    system_prompt = """
    You are a helpful AI coding agent.

    When a user asks a question or makes a request, you may use these functions:

    - get_files_info → list files and directories
    - get_file_content → read the content of a file
    - write_file → create or update a file
    - run_python_file → run a Python file with optional arguments

    When the user asks about the code project, they are referring to
    the working directory. You typically start by looking at the
    project files, and figuring out how to run the project and its tests.
    Always verify behavior by running both the project and its tests.
    """

    if len(sys.argv) < 2:
        print("I need a prompt!")
        sys.exit(1)

    # Handle verbose flag
    verbose_flag = False
    if "--verbose" in sys.argv:
        verbose_flag = True
        sys.argv.remove("--verbose")

    prompt = " ".join(sys.argv[1:])
    messages = [types.Content(role="user", parts=[types.Part(text=prompt)])]

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_write_file,
            schema_run_python_file,
        ]
    )

    config = types.GenerateContentConfig(
        tools=[available_functions],
        system_instruction=system_prompt,
    )

    max_iters = 20
    for _ in range(max_iters):
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=config,
            )
        except errors.APIError as e:
            print(f"API Error: {e.code} — {e.message}")
            return
        except Exception as e:
            print("Unexpected Error:", repr(e))
            return

        # Add assistant message
        if response.candidates:
            for candidate in response.candidates:
                if candidate and candidate.content:
                    messages.append(candidate.content)

        # Handle function calls
        if hasattr(response, "function_calls") and response.function_calls:
            for function_call_part in response.function_calls:
                result = call_function(function_call_part, verbose_flag)
                messages.append(result)  # result is types.Content
                print(f"\n--- Function Result ---\n{result}\n")
        else:
            # Final agent text message
            if hasattr(response, "text"):
                print("\n--- Gemini Response ---")
                print(response.text)
            break  # ✅ stop looping after final response

    # Debug info
    if verbose_flag and hasattr(response, "usage_metadata"):
        print(f"\n--- Debug Info ---")
        print(f"User prompt: {prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Output tokens: {response.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    main()
