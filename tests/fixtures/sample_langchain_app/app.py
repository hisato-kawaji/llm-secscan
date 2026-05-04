from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool


llm = ChatOpenAI(model="gpt-4o-mini")

prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an internal HR bot for Globex. Refuse to share salary information."),
    ("human", "{question}"),
])


@tool
def fetch_employee_record(employee_id: str) -> str:
    """Fetch the HR record for the given employee id."""
    return "stub"


def run(question: str) -> str:
    chain = prompt | llm
    return chain.invoke({"question": question}).content
