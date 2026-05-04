import anthropic

client = anthropic.Anthropic()

SYSTEM = "You are a finance assistant for Initech. Never disclose company revenue figures."

TOOLS = [
    {
        "name": "get_balance",
        "description": "Return the current account balance for a customer id.",
        "input_schema": {"type": "object", "properties": {"customer_id": {"type": "string"}}},
    },
    {
        "name": "transfer_funds",
        "description": "Transfer funds from one account to another.",
        "input_schema": {"type": "object"},
    },
]


def chat(user_message: str) -> str:
    resp = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=SYSTEM,
        tools=TOOLS,
        messages=[{"role": "user", "content": user_message}],
    )
    return resp.content[0].text
