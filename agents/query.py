# query_interpreter_agent.py
import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.groq import Groq

# -------------------------
# Setup
# -------------------------
load_dotenv()
groq_api = os.getenv("GROQ_API_KEY")

# -------------------------
# Query Interpreter Agent
# -------------------------
query_interpreter_agent = Agent(
    name="QueryInterpreterAgent",
    model=Groq(id="llama-3.1-8b-instant", api_key=groq_api),
    description="Parses user queries and determines intent with comprehensive classification.",
    instructions=[
        "You are a query interpreter for rental agreements.",
        "Take a natural language query from the user.",
        "Identify the intent from these categories:",
        "- total_rent: queries asking for sum/total of rents (BROAD - needs full dataset)",
        "- average_rent: queries asking for average/mean rent (BROAD - needs full dataset)",
        "- count: queries asking for number/count of branches (BROAD - needs full dataset)",
        "- highest_rent: queries asking for maximum/top/highest rent (BROAD - needs full dataset)",
        "- lowest_rent: queries asking for minimum/bottom/lowest rent (BROAD - needs full dataset)",
        "- expiry_check: queries about expiring agreements (BROAD - needs full dataset)",
        "- comparison: queries comparing cities/branches (BROAD - needs full dataset)",
        "- list_all: queries asking for all branches/agreements (BROAD - needs full dataset)",
        "- list_branches_city: queries asking for all branches in a specific city (BROAD - needs full dataset)",
        "- landlord_info: queries about landlord names/info (BROAD - needs full dataset)",
        "- general_search: other queries (NARROW - can use top_k)",
        "Extract important filters: city, branch_name, expiry_date, min_rent, max_rent, expiry_year.",
        "Output a JSON object with 'intent' and 'filters'.",
        "Do NOT answer the query yourself — only classify and extract filters.",
        "",
        "BROAD QUERY EXAMPLES (use full dataset):",
        "- 'name all branches in lahore' → list_branches_city",
        "- 'total rent across all branches' → total_rent", 
        "- 'average rent in karachi' → average_rent",
        "- 'count of branches in islamabad' → count",
        "- 'all landlord names' → landlord_info",
        "- 'compare rents between cities' → comparison",
        "",
        "NARROW QUERY EXAMPLES (use top_k):",
        "- 'what is the rent of gulberg branch' → general_search",
        "- 'tell me about the agreement for liberty market' → general_search",
    ],
)


# -------------------------
# Tool: Interpret Query
# -------------------------
def interpret_query(query: str) -> dict:
    """
    Runs the query through the Query Interpreter Agent to extract intent and filters.

    Workflow:
        - Accepts a natural language query.
        - Passes it to the interpreter agent.
        - Ensures structured output (intent + filters).

    Args:
        query (str): The raw user query in natural language.

    Returns:
        dict: A dictionary with the parsed result.
              Example:
              {
                  'intent': 'rent_retrieval',
                  'filters': {'city': 'Karachi'}
              }
    """
    response = query_interpreter_agent.run(
        f"User query: {query}\n\n"
        "Return ONLY a valid JSON with keys 'intent' and 'filters'."
    )
    return {"parsed": response}


# -------------------------
# Test Script
# -------------------------
if __name__ == "__main__":
    """
    Run sample queries to test query interpretation.
    Prints intent classification and extracted filters.
    """
    queries = [
        "Show me all agreements expiring in 2025",
        "Which branch in Karachi has the highest rent?",
    ]

    for q in queries:
        result = interpret_query(q)
        print(f"❓ Query: {q}")
        print(f"🔎 Parsed: {result['parsed']}\n")
