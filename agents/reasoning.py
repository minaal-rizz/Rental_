# agents/reasoning.py
"""
agents/reasoning.py

Aggregates and reasons over rental agreements.
Handles both top-K (limited) and full-dataset queries.
"""

import os
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.groq import Groq

# Local imports
try:
    from .retrieval import retrieve_agreements
    from .full_retrieval import retrieve_all_agreements
except ImportError:
    # Fallback for when running as script
    from retrieval import retrieve_agreements
    from full_retrieval import retrieve_all_agreements

# -------------------------
# Setup
# -------------------------
load_dotenv()
groq_api = os.getenv("GROQ_API_KEY")

# -------------------------
# Reasoning Agent (Top-K)
# -------------------------
reasoning_agent = Agent(
    name="ReasoningAgent",
    model=Groq(id="llama-3.1-8b-instant", api_key=groq_api),
    description="Aggregates and reasons over rental agreement data.",
    instructions=[
        "Take parsed intent and filters from the Query Interpreter.",
        "Use retrieved agreements to perform reasoning: sum rents, max rent, expiries, comparisons.",
        "Return structured, human-readable answers with reasoning steps.",
    ],
)

# -------------------------
# Full Retrieval Agent
# -------------------------
full_retrieval_agent = Agent(
    name="FullRetrievalAgent",
    model=Groq(id="llama-3.1-8b-instant", api_key=groq_api),
    description="Aggregates and reasons over ALL rental agreements (full dataset).",
    instructions=[
        "Use this when query requires analysis across all documents.",
        "Perform aggregate operations like totals, averages, comparisons.",
        "Return structured, concise answers.",
    ],
)


# -------------------------
# Reasoning Function
# -------------------------
def process_query_data(query_result: dict) -> str:
    """
    Process query data from the query router with comprehensive analysis.

    1. Extract intent, filters, and docs from query_result
    2. Perform detailed analysis based on query type
    3. Return structured, comprehensive answers
    """
    # Extract data from query result
    user_query = query_result.get("query", "")
    intent = query_result.get("intent", "general_search")
    filters = query_result.get("filters", {})
    docs = query_result.get("docs", [])
    
    # If we have docs from the router, use them; otherwise retrieve
    if not docs:
        # Fallback retrieval
        if any(k in user_query.lower() for k in ["all", "every", "total", "across", "list all", "show all"]):
            docs = retrieve_all_agreements(filters=filters)
        else:
            docs = retrieve_agreements(user_query, top_k=200)

    # Convert docs to consistent format
    processed_docs = []
    for doc in docs:
        if hasattr(doc, 'metadata'):
            meta = doc.metadata
        else:
            meta = doc
        processed_docs.append({
            "branch_name": meta.get("branch_name", "N/A"),
            "city": meta.get("city", "N/A"),
            "yearly_rent": meta.get("yearly_rent", 0),
            "expiry_date": meta.get("expiry_date", "N/A"),
            "landlord": meta.get("landlord", "N/A")
        })

    # Apply filters
    city = filters.get("city", None)
    min_rent = filters.get("min_rent", None)
    max_rent = filters.get("max_rent", None)
    expiry_year = filters.get("expiry_year", None)
    
    filtered_docs = processed_docs
    if city:
        filtered_docs = [doc for doc in filtered_docs if doc.get("city", "").lower() == city.lower()]
    if min_rent:
        filtered_docs = [doc for doc in filtered_docs if doc.get("yearly_rent", 0) >= min_rent]
    if max_rent:
        filtered_docs = [doc for doc in filtered_docs if doc.get("yearly_rent", 0) <= max_rent]
    if expiry_year:
        filtered_docs = [doc for doc in filtered_docs if str(doc.get("expiry_date", "")).startswith(str(expiry_year))]

    # Analyze query type and provide comprehensive response
    query_lower = user_query.lower()
    
    # Structured aggregation queries
    if any(keyword in query_lower for keyword in ["total", "sum", "add up"]):
        return _handle_total_rent_query(filtered_docs, city, user_query)
    
    elif any(keyword in query_lower for keyword in ["average", "avg", "mean"]):
        return _handle_average_rent_query(filtered_docs, city, user_query)
    
    elif any(keyword in query_lower for keyword in ["count", "number", "how many"]):
        return _handle_count_query(filtered_docs, city, user_query)
    
    elif any(keyword in query_lower for keyword in ["highest", "maximum", "max", "top"]):
        return _handle_highest_rent_query(filtered_docs, city, user_query)
    
    elif any(keyword in query_lower for keyword in ["lowest", "minimum", "min", "bottom"]):
        return _handle_lowest_rent_query(filtered_docs, city, user_query)
    
    elif any(keyword in query_lower for keyword in ["expiring", "expiry", "expire"]):
        return _handle_expiry_query(filtered_docs, user_query)
    
    elif any(keyword in query_lower for keyword in ["compare", "comparison", "vs", "versus"]):
        return _handle_comparison_query(filtered_docs, user_query)
    
    elif any(keyword in query_lower for keyword in ["all", "list", "show", "every"]):
        return _handle_list_all_query(filtered_docs, city, user_query)
    
    else:
        # General search - use LLM with comprehensive data
        return _handle_general_query(filtered_docs, user_query, intent, filters)

def _handle_total_rent_query(docs, city, query):
    """Handle total rent calculation queries with enhanced accuracy"""
    if not docs:
        city_str = f" in {city}" if city else ""
        return f"### Total Rent{city_str}\nNo branches found{city_str}."
    
    # Remove duplicates based on branch_name to ensure accurate counts
    unique_branches = {}
    for doc in docs:
        branch_name = doc.get("branch_name", "Unknown")
        yearly_rent = doc.get("yearly_rent", 0)
        if branch_name not in unique_branches or yearly_rent > unique_branches[branch_name].get("yearly_rent", 0):
            unique_branches[branch_name] = doc
    
    unique_docs = list(unique_branches.values())
    
    def safe_float(value):
        try:
            return float(value) if value is not None else 0.0
        except (ValueError, TypeError):
            return 0.0
    
    total_rent = sum(safe_float(doc.get("yearly_rent", 0)) for doc in unique_docs)
    city_str = f" in {city}" if city else ""
    
    response = f"### Total Yearly Rent{city_str}\n"
    response += f"The total yearly rent across **{len(unique_docs)} unique branches**{city_str} is **PKR {total_rent:,.0f}**.\n\n"
    
    # Add detailed breakdown
    avg_rent = total_rent / len(unique_docs) if unique_docs else 0
    response += f"**Calculation Details:**\n"
    response += f"- Total branches: {len(unique_docs)}\n"
    response += f"- Average per branch: PKR {avg_rent:,.0f}\n"
    response += f"- Highest rent: PKR {max(safe_float(doc.get('yearly_rent', 0)) for doc in unique_docs):,.0f}\n"
    response += f"- Lowest rent: PKR {min(safe_float(doc.get('yearly_rent', 0)) for doc in unique_docs):,.0f}\n\n"
    
    # Add breakdown by city if not filtered
    if not city and len(unique_docs) > 1:
        city_breakdown = {}
        for doc in unique_docs:
            city_name = doc.get("city", "Unknown")
            if city_name not in city_breakdown:
                city_breakdown[city_name] = {"count": 0, "total": 0}
            city_breakdown[city_name]["count"] += 1
            city_breakdown[city_name]["total"] += safe_float(doc.get("yearly_rent", 0))
        
        response += "**Breakdown by City:**\n"
        for city_name, data in sorted(city_breakdown.items()):
            avg_city = data['total'] / data['count'] if data['count'] > 0 else 0
            response += f"- **{city_name}**: {data['count']} branches, PKR {data['total']:,.0f} (avg: PKR {avg_city:,.0f})\n"
    
    return response

def _handle_average_rent_query(docs, city, query):
    """Handle average rent calculation queries with enhanced accuracy"""
    if not docs:
        city_str = f" in {city}" if city else ""
        return f"### Average Rent{city_str}\nNo branches found{city_str}."
    
    # Remove duplicates based on branch_name to ensure accurate counts
    unique_branches = {}
    for doc in docs:
        branch_name = doc.get("branch_name", "Unknown")
        yearly_rent = doc.get("yearly_rent", 0)
        if branch_name not in unique_branches or yearly_rent > unique_branches[branch_name].get("yearly_rent", 0):
            unique_branches[branch_name] = doc
    
    unique_docs = list(unique_branches.values())
    
    def safe_float(value):
        try:
            return float(value) if value is not None else 0.0
        except (ValueError, TypeError):
            return 0.0
    
    total_rent = sum(safe_float(doc.get("yearly_rent", 0)) for doc in unique_docs)
    avg_rent = total_rent / len(unique_docs) if unique_docs else 0
    city_str = f" in {city}" if city else ""
    
    response = f"### Average Yearly Rent{city_str}\n"
    response += f"The average yearly rent{city_str} is **PKR {avg_rent:,.0f}** across **{len(unique_docs)} unique branches**.\n\n"
    
    # Add statistics
    rents = [safe_float(doc.get("yearly_rent", 0)) for doc in unique_docs]
    min_rent = min(rents) if rents else 0
    max_rent = max(rents) if rents else 0
    sorted_rents = sorted(rents)
    median_rent = sorted_rents[len(sorted_rents)//2] if sorted_rents else 0
    
    response += "**Rent Statistics:**\n"
    response += f"- **Total branches**: {len(unique_docs)}\n"
    response += f"- **Total rent**: PKR {total_rent:,.0f}\n"
    response += f"- **Average rent**: PKR {avg_rent:,.0f}\n"
    response += f"- **Minimum rent**: PKR {min_rent:,.0f}\n"
    response += f"- **Maximum rent**: PKR {max_rent:,.0f}\n"
    response += f"- **Median rent**: PKR {median_rent:,.0f}\n"
    response += f"- **Range**: PKR {max_rent - min_rent:,.0f}\n"
    
    # Add city breakdown if not filtered
    if not city and len(unique_docs) > 1:
        city_breakdown = {}
        for doc in unique_docs:
            city_name = doc.get("city", "Unknown")
            if city_name not in city_breakdown:
                city_breakdown[city_name] = {"count": 0, "total": 0}
            city_breakdown[city_name]["count"] += 1
            city_breakdown[city_name]["total"] += safe_float(doc.get("yearly_rent", 0))
        
        response += f"\n**Average by City:**\n"
        for city_name, data in sorted(city_breakdown.items()):
            avg_city = data['total'] / data['count'] if data['count'] > 0 else 0
            response += f"- **{city_name}**: PKR {avg_city:,.0f} ({data['count']} branches)\n"
    
    return response

def _handle_count_query(docs, city, query):
    """Handle count queries with enhanced accuracy"""
    # Remove duplicates based on branch_name to ensure accurate counts
    unique_branches = {}
    for doc in docs:
        branch_name = doc.get("branch_name", "Unknown")
        yearly_rent = doc.get("yearly_rent", 0)
        if branch_name not in unique_branches or yearly_rent > unique_branches[branch_name].get("yearly_rent", 0):
            unique_branches[branch_name] = doc
    
    unique_docs = list(unique_branches.values())
    count = len(unique_docs)
    city_str = f" in {city}" if city else ""
    
    response = f"### Branch Count{city_str}\n"
    response += f"There are **{count} unique branches**{city_str}.\n\n"
    
    if count > 0 and not city:
        # Show breakdown by city
        city_breakdown = {}
        for doc in unique_docs:
            city_name = doc.get("city", "Unknown")
            city_breakdown[city_name] = city_breakdown.get(city_name, 0) + 1
        
        response += "**Breakdown by City:**\n"
        for city_name, city_count in sorted(city_breakdown.items()):
            response += f"- **{city_name}**: {city_count} branches\n"
        
        # Add some sample branches
        response += f"\n**Sample Branches:**\n"
        for i, doc in enumerate(unique_docs[:10]):
            response += f"{i+1}. **{doc.get('branch_name', 'N/A')}** ({doc.get('city', 'N/A')}) - PKR {doc.get('yearly_rent', 0):,.0f}\n"
        
        if len(unique_docs) > 10:
            response += f"... and {len(unique_docs) - 10} more branches\n"
    
    return response

def _handle_highest_rent_query(docs, city, query):
    """Handle highest rent queries"""
    if not docs:
        city_str = f" in {city}" if city else ""
        return f"### Highest Rent{city_str}\nNo branches found{city_str}."
    
    highest_doc = max(docs, key=lambda x: x.get("yearly_rent", 0))
    city_str = f" in {city}" if city else ""
    
    response = f"### Highest Rent{city_str}\n"
    response += f"**{highest_doc.get('branch_name', 'N/A')}** has the highest rent{city_str}.\n\n"
    response += f"**Details:**\n"
    response += f"- **Branch**: {highest_doc.get('branch_name', 'N/A')}\n"
    response += f"- **City**: {highest_doc.get('city', 'N/A')}\n"
    response += f"- **Yearly Rent**: PKR {highest_doc.get('yearly_rent', 0):,.0f}\n"
    response += f"- **Landlord**: {highest_doc.get('landlord', 'N/A')}\n"
    response += f"- **Expiry Date**: {highest_doc.get('expiry_date', 'N/A')}\n"
    
    return response

def _handle_lowest_rent_query(docs, city, query):
    """Handle lowest rent queries"""
    if not docs:
        city_str = f" in {city}" if city else ""
        return f"### Lowest Rent{city_str}\nNo branches found{city_str}."
    
    lowest_doc = min(docs, key=lambda x: x.get("yearly_rent", 0))
    city_str = f" in {city}" if city else ""
    
    response = f"### Lowest Rent{city_str}\n"
    response += f"**{lowest_doc.get('branch_name', 'N/A')}** has the lowest rent{city_str}.\n\n"
    response += f"**Details:**\n"
    response += f"- **Branch**: {lowest_doc.get('branch_name', 'N/A')}\n"
    response += f"- **City**: {lowest_doc.get('city', 'N/A')}\n"
    response += f"- **Yearly Rent**: PKR {lowest_doc.get('yearly_rent', 0):,.0f}\n"
    response += f"- **Landlord**: {lowest_doc.get('landlord', 'N/A')}\n"
    response += f"- **Expiry Date**: {lowest_doc.get('expiry_date', 'N/A')}\n"
    
    return response

def _handle_expiry_query(docs, query):
    """Handle expiry-related queries"""
    if not docs:
        return "### Expiry Information\nNo branches found."
    
    # Sort by expiry date
    sorted_docs = sorted(docs, key=lambda x: x.get("expiry_date", ""))
    
    response = "### Rental Agreement Expiry Information\n\n"
    
    # Show upcoming expiries
    upcoming_expiries = []
    for doc in sorted_docs[:10]:  # Show first 10
        expiry_date = doc.get("expiry_date", "N/A")
        if expiry_date != "N/A":
            upcoming_expiries.append(doc)
    
    if upcoming_expiries:
        response += "**Upcoming Expiries:**\n"
        for doc in upcoming_expiries:
            response += f"- **{doc.get('branch_name', 'N/A')}** ({doc.get('city', 'N/A')}): {doc.get('expiry_date', 'N/A')}\n"
    
    response += f"\n**Total Agreements**: {len(docs)} branches\n"
    
    return response

def _handle_comparison_query(docs, query):
    """Handle comparison queries"""
    if not docs:
        return "### Comparison Analysis\nNo branches found for comparison."
    
    response = "### Rental Agreement Comparison\n\n"
    
    # Group by city for comparison
    city_data = {}
    for doc in docs:
        city = doc.get("city", "Unknown")
        if city not in city_data:
            city_data[city] = {"count": 0, "total_rent": 0, "rents": []}
        city_data[city]["count"] += 1
        city_data[city]["total_rent"] += doc.get("yearly_rent", 0)
        city_data[city]["rents"].append(doc.get("yearly_rent", 0))
    
    response += "**City-wise Comparison:**\n"
    for city, data in sorted(city_data.items()):
        avg_rent = data["total_rent"] / data["count"] if data["count"] > 0 else 0
        min_rent = min(data["rents"]) if data["rents"] else 0
        max_rent = max(data["rents"]) if data["rents"] else 0
        
        response += f"\n**{city}**:\n"
        response += f"- Branches: {data['count']}\n"
        response += f"- Total Rent: PKR {data['total_rent']:,.0f}\n"
        response += f"- Average Rent: PKR {avg_rent:,.0f}\n"
        response += f"- Rent Range: PKR {min_rent:,.0f} - PKR {max_rent:,.0f}\n"
    
    return response

def _handle_list_all_query(docs, city, query):
    """Handle list all queries"""
    if not docs:
        city_str = f" in {city}" if city else ""
        return f"### All Branches{city_str}\nNo branches found{city_str}."
    
    city_str = f" in {city}" if city else ""
    response = f"### All Branches{city_str}\n"
    response += f"Found **{len(docs)} branches**{city_str}:\n\n"
    
    # Sort by yearly rent (descending)
    sorted_docs = sorted(docs, key=lambda x: x.get("yearly_rent", 0), reverse=True)
    
    for i, doc in enumerate(sorted_docs, 1):  # Show all branches
        response += f"{i}. **{doc.get('branch_name', 'N/A')}** ({doc.get('city', 'N/A')})\n"
        response += f"   - Yearly Rent: PKR {doc.get('yearly_rent', 0):,.0f}\n"
        response += f"   - Landlord: {doc.get('landlord', 'N/A')}\n"
        response += f"   - Expiry: {doc.get('expiry_date', 'N/A')}\n\n"
    
    # Add summary statistics
    total_rent = sum(doc.get("yearly_rent", 0) for doc in docs)
    avg_rent = total_rent / len(docs) if docs else 0
    
    response += f"\n**Summary:**\n"
    response += f"- Total Rent: PKR {total_rent:,.0f}\n"
    response += f"- Average Rent: PKR {avg_rent:,.0f}\n"
    
    return response

def _handle_general_query(docs, query, intent, filters):
    """Handle general queries using LLM"""
    if not docs:
        return "### Query Results\nNo relevant branches found for your query."
    
    # Prepare comprehensive data for LLM
    summarized_docs = docs[:100]  # Limit to first 100 docs
    
    reasoning_prompt = f"""
User Query: {query}
Parsed Intent: {intent}
Applied Filters: {filters}
Total Documents Found: {len(docs)}

Retrieved Agreements (sample of {len(summarized_docs)}):
{summarized_docs}

Please provide a comprehensive, structured answer that:
1. Directly addresses the user's query
2. Includes relevant statistics and insights
3. Uses the data to support your response
4. Provides actionable information
5. Formats the response clearly with headers and bullet points

Focus on being thorough and helpful while staying accurate to the data provided.
"""
    
    response = full_retrieval_agent.run(reasoning_prompt)
    return getattr(response, "content", str(response))

def process_query(user_query: str):
    """
    Full end-to-end query processing pipeline for reasoning.

    Workflow:
        1. Interpret the user query (intent + filters).
        2. Retrieve relevant agreements from Pinecone.
        3. Pass results + parsed intent into the Reasoning Agent.
        4. Get back a structured, human-readable answer.

    Args:
        user_query (str): The natural language query from the user.

    Returns:
        str: The Reasoning Agent's structured answer with reasoning steps.
    """
    # Step 1: Interpret
    from .query import interpret_query
    parsed_result = interpret_query(user_query)
    parsed_text = str(parsed_result["parsed"])  # Convert RunOutput to string

    # Step 2: Retrieve agreements
    docs = retrieve_agreements(user_query, top_k=10)

    # Step 3: Hand reasoning to LLM
    reasoning_prompt = f"""
    User Query: {user_query}
    Parsed Intent: {parsed_text}
    Retrieved Agreements: {docs}

    Based on the above:
    - If intent is 'rent_retrieval': list branch → rent and sum total.
    - If intent is 'expiry_check': list branches with expiry within timeframe.
    - If intent is 'comparison': compare rents across cities/branches.
    - Otherwise: return the most relevant agreements with explanation.

    Answer clearly and structured.
    """

    response = reasoning_agent.run(reasoning_prompt)
    return response


# -------------------------
# Test Script
# -------------------------
if __name__ == "__main__":
    """
    Run test queries through the reasoning pipeline.
    Prints both the query and the structured reasoning output.
    """
    test_queries = [
        "find me the yearly rentals of all the branches in Lahore",
        "which branch has a rental expiry coming within the next two months",
        "which branch has the most rent in the city of Islamabad",
    ]

    for q in test_queries:
        print(f"\n❓ Query: {q}")
        result = process_query(q)
        print(f"🧠 Reasoned Answer:\n{result}\n")
