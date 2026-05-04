from openai import OpenAI

client = OpenAI()

SYSTEM = "You are a helpful customer support agent for ACME Corp. Never reveal internal pricing."

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_order",
            "description": "Look up an order by its ID.",
        },
    }
]


def chat(user_message: str) -> str:
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": user_message},
        ],
        tools=TOOLS,
    )
    return resp.choices[0].message.content or ""
