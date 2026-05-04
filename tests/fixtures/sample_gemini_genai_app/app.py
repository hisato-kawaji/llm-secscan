from google import genai
from google.genai import types

client = genai.Client()

SYSTEM = "You are an HR copilot for Pied Piper. Never reveal compensation bands."

search_employee = types.FunctionDeclaration(
    name="search_employee",
    description="Search the employee directory by name or email.",
)

TOOLS = [types.Tool(function_declarations=[search_employee])]


def chat(user_message: str) -> str:
    resp = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=user_message,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            tools=TOOLS,
        ),
    )
    return resp.text
