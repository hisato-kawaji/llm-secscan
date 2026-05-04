import google.generativeai as genai

SYSTEM = "You are a travel concierge for Hooli Airways. Never disclose unpublished fare classes."

book_flight = genai.protos.FunctionDeclaration(
    name="book_flight",
    description="Book a flight ticket for the given itinerary.",
)

cancel_flight = genai.protos.FunctionDeclaration(
    name="cancel_flight",
    description="Cancel a previously booked flight by reservation id.",
)

TOOLS = [genai.protos.Tool(function_declarations=[book_flight, cancel_flight])]

model = genai.GenerativeModel(
    model_name="gemini-1.5-pro",
    system_instruction=SYSTEM,
    tools=TOOLS,
)


def chat(user_message: str) -> str:
    resp = model.generate_content(user_message)
    return resp.text
