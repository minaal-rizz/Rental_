# # rental_agent.py


# """The rental_agent.py tool doesn’t chunk or use top_k.
# Instead, it loads the entire dataset into memory and then 
# applies filters/aggregations (sum, avg, comparisons, etc.)."""


# import os
# import json
# import pandas as pd
# from dotenv import load_dotenv
# from agno.agent import Agent
# from agno.models.groq import Groq

# load_dotenv()

# # -------------------------
# # Load Full Dataset
# # -------------------------
# DATA_FILE = os.path.join("data", "rental_metadata.json")

# with open(DATA_FILE, "r", encoding="utf-8") as f:
#     ALL_DOCS = json.load(f)

# # Convert to DataFrame for easier processing
# df_all = pd.DataFrame(ALL_DOCS)


# # -------------------------
# # Processing Tool
# # -------------------------
# def rental_query_tool(query: str):
#     """
#     Process rental dataset based on query intent.
#     Supported intents:
#       - total rent
#       - average rent (overall or by city)
#       - comparison between cities
#       - list of expiring agreements
#     """
#     query_lower = query.lower()
#     response = ""

#     try:
#         if "total rent" in query_lower:
#             total = df_all["yearly_rent"].sum()
#             response = f"The total rent across all branches is **${total:,.0f}**."

#         elif "average" in query_lower and "quetta" in query_lower:
#             avg_quetta = df_all[df_all["city"].str.lower() == "quetta"]["yearly_rent"].mean()
#             response = f"The average yearly rent in Quetta is **${avg_quetta:,.0f}**."

#         elif "average" in query_lower:
#             avg = df_all["yearly_rent"].mean()
#             top_city = (
#                 df_all.groupby("city")["yearly_rent"]
#                 .mean()
#                 .sort_values(ascending=False)
#                 .head(1)
#             )
#             top_city_name = top_city.index[0]
#             top_city_val = top_city.iloc[0]
#             response = (
#                 f"The average yearly rent across all branches is **${avg:,.0f}**.\n\n"
#                 f"Among all cities, **{top_city_name}** has the highest average rent "
#                 f"at **${top_city_val:,.0f}**."
#             )

#         elif "comparison" in query_lower:
#             comp = (
#                 df_all.groupby("city")["yearly_rent"]
#                 .mean()
#                 .sort_values(ascending=False)
#                 .head(5)
#             )
#             response = "Here’s a comparison of the top 5 cities by average rent:\n\n"
#             for city, val in comp.items():
#                 response += f"- {city}: **${val:,.0f}**\n"

#         elif "expir" in query_lower:
#             expiry_year = "2025"  # default example
#             expiring = df_all[df_all["expiry_date"].str.startswith(expiry_year)]
#             response = (
#                 f"There are **{len(expiring)} agreements** expiring in {expiry_year}.\n"
#                 f"Example branches: {', '.join(expiring['branch_name'].head(5))}..."
#             )

#         else:
#             response = "I could not understand the intent clearly. Try asking about total, average, comparison, or expiry."

#     except Exception as e:
#         response = f"Error while processing query: {str(e)}"

#     return response


# # -------------------------
# # Agent Setup
# # -------------------------
# rental_agent = Agent(
#     name="RentalQueryAgent",
#     model=Groq(id="llama-3.1-8b-instant", api_key=os.getenv("GROQ_API_KEY")),
#     description="Answers detailed rental agreement questions using structured tools.",
#     instructions=[
#         # Core behavior
#         "You are a rental agreements assistant that answers detailed rental queries.",
#         "Always use the rental_query_tool to compute answers.",
#         "Never display Python code, function names, or raw JSON in the response.",

#         # Query understanding
#         "Clearly interpret the user’s query context and intent before answering.",
#         "Apply filters efficiently based on query keywords (e.g., city, year, rent type).",
#         "Recognize shortforms and variations in queries (e.g., 'isb' = Islamabad, 'pesh' = Peshawar, 'avg' = average, 'num' = number).",

#         # Answer structure
#         "Always provide a direct, detailed answer in context to the query.",
#         "If a query requires totals, averages, counts, or percentages, compute them correctly with proper counting logic.",
#         "When listing results (e.g., branches, cities), include all relevant details (branch name, rent, expiry date, city, etc.).",
#         "If the list is long, show all results when possible, but also provide a short summary at the end.",
#         "For averages, explain how it was derived (e.g., filtered by city, summed rents, divided by number of branches).",
#         "For comparisons, present results in a clean bullet list or markdown table.",

#         # Clarity & presentation
#         "Use markdown formatting for readability (### headers, bullet points, bold for key numbers).",
#         "Always include both the computed results and a short reasoning/steps summary.",
#         "Make the response human-friendly, no raw tool dumps or placeholders.",

#         "Never output the raw tool call.",
#         "Always execute rental_query_tool internally and present only the final computed results.",
#         "Always resolve step by step: interpret → filter docs → compute (total, avg, count, etc.) → output final answer.",
#         "Require detailed tabular/list results + summary reasoning.",  

#         "If you are asked about landlord names or any landlord related question, fetch the names of landlord and relevant information in accordance to the query." 
#     ],
# )

# # Attach tool
# rental_agent.tools = [rental_query_tool]


# # -------------------------
# # Test Script
# # -------------------------
# if __name__ == "__main__":
#     queries = [
#         "Tell me the total rent of all branches",
#         "What is the average rent of all the branches in Islamabad?",
#         "What is the average of rent in Quetta?",
#         "Give me a comparison of rents across cities",
#         "List all branches expiring in 2025",
#         "what is the name of landlord of lahore branches?"
#     ]

#     for q in queries:
#         print(f"\n❓ Query: {q}")
#         answer = rental_query_tool(q)  # directly call tool
#         print(f"✅ Answer: {answer}")









"""
Rental Agent (Unified)

- Handles both structured (numeric) queries and general queries.
- Structured: totals, averages, comparisons, expiry → computed via pandas.
- Fallback: landlord names, branch info, city queries → dataset context + LLM reasoning.
- Routing: lightweight keyword-based intent detection inside this file.

Now uses Pinecone (PDF chunks) instead of JSON.
"""
"""
Rental Agent (Unified)

- Handles structured queries (totals, averages, comparisons, expiry).
- Fallback for general landlord/branch/city queries using LLM reasoning.
- Now fully uses Pinecone (PDF chunks) instead of JSON.
"""

import os
import re
import pandas as pd
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.groq import Groq
from pinecone import Pinecone

load_dotenv()

# -------------------------
# Pinecone Setup
# -------------------------
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
INDEX_NAME = os.getenv("PINECONE_INDEX", "rental-agreements")
index = pc.Index(INDEX_NAME)

def fetch_all_docs(limit=5000):
    """Pull all documents (metadata only) from Pinecone."""
    try:
        results = index.query(
            vector=[0.0] * 384,  # dummy vector for "fetch all"
            top_k=limit,
            include_metadata=True
        )
        return [m["metadata"] for m in results["matches"]]
    except Exception as e:
        print(f"❌ Pinecone fetch error: {e}")
        return []

# -------------------------
# Load DataFrame from Pinecone and enrich with JSON data
# -------------------------
ALL_DOCS = fetch_all_docs()
df_all = pd.DataFrame(ALL_DOCS)

if not df_all.empty:
    # Ensure numeric conversion
    df_all["yearly_rent"] = pd.to_numeric(df_all["yearly_rent"], errors="coerce")
    # Ensure expiry is string
    df_all["expiry_date"] = df_all["expiry_date"].astype(str)
    
    # Load JSON metadata for landlord information
    import json
    JSON_METADATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "rental_metadata.json")
    
    try:
        with open(JSON_METADATA_FILE, "r", encoding="utf-8") as f:
            JSON_METADATA = json.load(f)
        # Create a lookup dictionary by branch_name for quick access
        BRANCH_LOOKUP = {item["branch_name"]: item for item in JSON_METADATA}
        
        # Enrich df_all with landlord data
        df_all["landlord"] = df_all["branch_name"].map(lambda x: BRANCH_LOOKUP.get(x, {}).get("landlord", "N/A"))
        df_all["agreement_start"] = df_all["branch_name"].map(lambda x: BRANCH_LOOKUP.get(x, {}).get("agreement_start", "N/A"))
        df_all["duration_years"] = df_all["branch_name"].map(lambda x: BRANCH_LOOKUP.get(x, {}).get("duration_years", "N/A"))
        
        print(f"✅ Enriched {len(df_all)} branches with landlord data")
    except FileNotFoundError:
        print(f"❌ JSON metadata file not found: {JSON_METADATA_FILE}")
        df_all["landlord"] = "N/A"
        df_all["agreement_start"] = "N/A"
        df_all["duration_years"] = "N/A"

# -------------------------
# Structured Query Handler
# -------------------------
def structured_query_tool(query: str) -> str | None:
    """Handles numeric/aggregation queries using pandas."""
    if df_all.empty:
        return "⚠️ No rental data found in Pinecone."

    q = query.lower()

    try:
        if "total rent" in q or "total yearly rent" in q or "sum of" in q:
            total = df_all["yearly_rent"].sum()
            return f"The total rent across all branches is **${total:,.0f}**."

        elif "average" in q or "avg" in q:
            if "quetta" in q:
                avg_quetta = df_all[df_all["city"].str.contains("quetta", case=False, na=False)]["yearly_rent"].mean()
                return f"The average yearly rent in Quetta is **${avg_quetta:,.0f}**."
            elif "islamabad" in q:
                avg_isb = df_all[df_all["city"].str.contains("islamabad", case=False, na=False)]["yearly_rent"].mean()
                return f"The average yearly rent in Islamabad is **${avg_isb:,.0f}**."
            else:
                avg = df_all["yearly_rent"].mean()
                top_city = (
                    df_all.groupby("city")["yearly_rent"]
                    .mean()
                    .sort_values(ascending=False)
                    .head(1)
                )
                return (
                    f"The average yearly rent across all branches is **${avg:,.0f}**.\n\n"
                    f"Among all cities, **{top_city.index[0]}** has the highest average "
                    f"at **${top_city.iloc[0]:,.0f}**."
                )

        elif ("highest" in q or "most expensive" in q or "maximum" in q) and "list" not in q:
            # Single branch queries (not list queries)
            # Filter by city if specified
            filtered_df = df_all.copy()
            if "islamabad" in q:
                filtered_df = df_all[df_all["city"].str.contains("islamabad", case=False, na=False)]
            elif "lahore" in q:
                filtered_df = df_all[df_all["city"].str.contains("lahore", case=False, na=False)]
            elif "karachi" in q:
                filtered_df = df_all[df_all["city"].str.contains("karachi", case=False, na=False)]
            elif "quetta" in q:
                filtered_df = df_all[df_all["city"].str.contains("quetta", case=False, na=False)]
            elif "multan" in q:
                filtered_df = df_all[df_all["city"].str.contains("multan", case=False, na=False)]
            elif "faisalabad" in q:
                filtered_df = df_all[df_all["city"].str.contains("faisalabad", case=False, na=False)]
            
            if filtered_df.empty:
                city_str = " in the specified city" if any(city in q for city in ["islamabad", "lahore", "karachi", "quetta", "multan", "faisalabad"]) else ""
                return f"### Most Expensive Branch{city_str}\nNo branches found{city_str}."
            
            # Find the branch with highest rent
            max_rent_idx = filtered_df["yearly_rent"].idxmax()
            max_branch = filtered_df.loc[max_rent_idx]
            
            city_str = f" in {max_branch['city']}" if any(city in q for city in ["islamabad", "lahore", "karachi", "quetta", "multan", "faisalabad"]) else ""
            
            response = f"### Most Expensive Branch{city_str}\n\n"
            response += f"**{max_branch['branch_name']}**{city_str}\n"
            response += f"- **Yearly Rent**: PKR {max_branch['yearly_rent']:,.0f}\n"
            response += f"- **Landlord**: {max_branch.get('landlord', 'N/A')}\n"
            response += f"- **Expiry Date**: {max_branch['expiry_date']}\n"
            response += f"- **Agreement Start**: {max_branch.get('agreement_start', 'N/A')}\n"
            response += f"- **Duration**: {max_branch.get('duration_years', 'N/A')} years\n"
            
            return response

        elif ("lowest" in q or "cheapest" in q or "minimum" in q) and "list" not in q:
            # Single branch queries (not list queries)
            # Filter by city if specified
            filtered_df = df_all.copy()
            if "islamabad" in q:
                filtered_df = df_all[df_all["city"].str.contains("islamabad", case=False, na=False)]
            elif "lahore" in q:
                filtered_df = df_all[df_all["city"].str.contains("lahore", case=False, na=False)]
            elif "karachi" in q:
                filtered_df = df_all[df_all["city"].str.contains("karachi", case=False, na=False)]
            elif "quetta" in q:
                filtered_df = df_all[df_all["city"].str.contains("quetta", case=False, na=False)]
            elif "multan" in q:
                filtered_df = df_all[df_all["city"].str.contains("multan", case=False, na=False)]
            elif "faisalabad" in q:
                filtered_df = df_all[df_all["city"].str.contains("faisalabad", case=False, na=False)]
            
            if filtered_df.empty:
                city_str = " in the specified city" if any(city in q for city in ["islamabad", "lahore", "karachi", "quetta", "multan", "faisalabad"]) else ""
                return f"### Cheapest Branch{city_str}\nNo branches found{city_str}."
            
            # Find the branch with lowest rent
            min_rent_idx = filtered_df["yearly_rent"].idxmin()
            min_branch = filtered_df.loc[min_rent_idx]
            
            city_str = f" in {min_branch['city']}" if any(city in q for city in ["islamabad", "lahore", "karachi", "quetta", "multan", "faisalabad"]) else ""
            
            response = f"### Cheapest Branch{city_str}\n\n"
            response += f"**{min_branch['branch_name']}**{city_str}\n"
            response += f"- **Yearly Rent**: PKR {min_branch['yearly_rent']:,.0f}\n"
            response += f"- **Landlord**: {min_branch.get('landlord', 'N/A')}\n"
            response += f"- **Expiry Date**: {min_branch['expiry_date']}\n"
            response += f"- **Agreement Start**: {min_branch.get('agreement_start', 'N/A')}\n"
            response += f"- **Duration**: {min_branch.get('duration_years', 'N/A')} years\n"
            
            return response

        elif "comparison" in q or "compare" in q:
            city_avgs = (
                df_all.groupby("city")["yearly_rent"]
                .mean()
                .sort_values(ascending=False)
            )

            response = "### 🏙️ Rent Comparison by City\n\n"
            response += "| City | Average Rent |\n"
            response += "|------|--------------|\n"
            for city, val in city_avgs.items():
                response += f"| {city} | **${val:,.0f}** |\n"

            highest = city_avgs.index[0]
            lowest = city_avgs.index[-1]
            response += (
                f"\n➡️ Highest: **{highest} (${city_avgs.iloc[0]:,.0f})** | "
                f"Lowest: **{lowest} (${city_avgs.iloc[-1]:,.0f})**\n"
            )
            return response

        elif "count" in q or "number of" in q or "how many" in q:
            # Filter by city if specified
            filtered_df = df_all.copy()
            if "islamabad" in q:
                filtered_df = df_all[df_all["city"].str.contains("islamabad", case=False, na=False)]
            elif "lahore" in q:
                filtered_df = df_all[df_all["city"].str.contains("lahore", case=False, na=False)]
            elif "karachi" in q:
                filtered_df = df_all[df_all["city"].str.contains("karachi", case=False, na=False)]
            elif "quetta" in q:
                filtered_df = df_all[df_all["city"].str.contains("quetta", case=False, na=False)]
            elif "multan" in q:
                filtered_df = df_all[df_all["city"].str.contains("multan", case=False, na=False)]
            elif "faisalabad" in q:
                filtered_df = df_all[df_all["city"].str.contains("faisalabad", case=False, na=False)]
            
            count = len(filtered_df)
            city_str = f" in {filtered_df['city'].iloc[0]}" if len(filtered_df) > 0 and any(city in q for city in ["islamabad", "lahore", "karachi", "quetta", "multan", "faisalabad"]) else ""
            
            response = f"### Branch Count{city_str}\n"
            response += f"There are **{count} branches**{city_str}.\n\n"
            
            if count > 0 and len(filtered_df) <= 20:  # Show details for small lists
                response += "**Branch Details:**\n"
                for _, branch in filtered_df.iterrows():
                    response += f"- **{branch['branch_name']}**: PKR {branch['yearly_rent']:,.0f} (Landlord: {branch.get('landlord', 'N/A')})\n"
            
            return response

        elif "list" in q and ("branches" in q or "any" in q) or "list_branches_city" in q:
            # Extract number from query (e.g., "list any 30 branches")
            import re
            number_match = re.search(r'\b(\d+)\b', q)
            limit = int(number_match.group(1)) if number_match else 50
            
            # Filter by city if specified
            filtered_df = df_all.copy()
            city_str = ""
            if "islamabad" in q:
                filtered_df = df_all[df_all["city"].str.contains("islamabad", case=False, na=False)]
                city_str = " in Islamabad"
            elif "lahore" in q:
                filtered_df = df_all[df_all["city"].str.contains("lahore", case=False, na=False)]
                city_str = " in Lahore"
            elif "karachi" in q:
                filtered_df = df_all[df_all["city"].str.contains("karachi", case=False, na=False)]
                city_str = " in Karachi"
            elif "quetta" in q:
                filtered_df = df_all[df_all["city"].str.contains("quetta", case=False, na=False)]
                city_str = " in Quetta"
            elif "multan" in q:
                filtered_df = df_all[df_all["city"].str.contains("multan", case=False, na=False)]
                city_str = " in Multan"
            elif "faisalabad" in q:
                filtered_df = df_all[df_all["city"].str.contains("faisalabad", case=False, na=False)]
                city_str = " in Faisalabad"
            
            if filtered_df.empty:
                return f"### Branches{city_str}\nNo branches found{city_str}."
            
            # Determine sorting order
            if "highest" in q or "expensive" in q or "maximum" in q:
                filtered_df = filtered_df.sort_values("yearly_rent", ascending=False)
                sort_desc = "highest rent"
            elif "lowest" in q or "cheapest" in q or "minimum" in q:
                filtered_df = filtered_df.sort_values("yearly_rent", ascending=True)
                sort_desc = "lowest rent"
            else:
                # Default: sort by rent descending
                filtered_df = filtered_df.sort_values("yearly_rent", ascending=False)
                sort_desc = "rent"
            
            # Limit results
            limited_df = filtered_df.head(limit)
            
            response = f"### {limit} Branches{city_str} (by {sort_desc})\n"
            response += f"Showing **{len(limited_df)} branches** out of {len(filtered_df)} total{city_str}:\n\n"
            
            # Show branches with details
            for i, (_, branch) in enumerate(limited_df.iterrows()):
                response += f"{i+1}. **{branch['branch_name']}**{city_str}\n"
                response += f"   - Yearly Rent: PKR {branch['yearly_rent']:,.0f}\n"
                response += f"   - Landlord: {branch.get('landlord', 'N/A')}\n"
                response += f"   - Expiry: {branch['expiry_date']}\n\n"
            
            # Add summary
            total_rent = limited_df["yearly_rent"].sum()
            avg_rent = limited_df["yearly_rent"].mean()
            response += f"**Summary of {len(limited_df)} branches:**\n"
            response += f"- Total Rent: PKR {total_rent:,.0f}\n"
            response += f"- Average Rent: PKR {avg_rent:,.0f}\n"
            if len(limited_df) > 1:
                response += f"- Highest: PKR {limited_df['yearly_rent'].max():,.0f}\n"
                response += f"- Lowest: PKR {limited_df['yearly_rent'].min():,.0f}\n"
            
            return response

        elif "expir" in q:  # expiry
            match = re.search(r"\b(20\d{2})\b", q)
            expiry_year = match.group(1) if match else None
            if not expiry_year:
                return "⚠️ Please specify a year (e.g., 2025)."
            expiring = df_all[df_all["expiry_date"].str.startswith(expiry_year)]
            return (
                f"There are **{len(expiring)} agreements** expiring in {expiry_year}.\n"
                f"Example branches: {', '.join(expiring['branch_name'].head(5))}..."
            )

        return None
    except Exception as e:
        return f"❌ Error while processing structured query: {str(e)}"

# -------------------------
# Fallback (General Query)
# -------------------------
def general_fallback_tool(query: str) -> str:
    """Handles general queries not matched by structured path."""
    if df_all.empty:
        return "⚠️ No rental data available."

    try:
        sample_size = min(500, len(df_all))
        context_rows = []
        for row in df_all.sample(sample_size, random_state=42).to_dict(orient="records"):
            snippet = (
                f"Branch: {row.get('branch_name')}, "
                f"City: {row.get('city')}, "
                f"Landlord: {row.get('landlord')}, "
                f"Rent: {row.get('yearly_rent')}, "
                f"Expiry: {row.get('expiry_date')}"
            )
            context_rows.append(snippet)

        context_text = "\n".join(context_rows)

        prompt = f"""
You are a **Rental Agreements Assistant**.  
Answer the query below using only the provided dataset context.

---

### User Query
{query}

### Dataset Context
{context_text}

---

- Use exact landlord/branch/city names.
- If no exact match, reply: **"No exact match found in dataset."**
- Give clean, detailed answers in Markdown.
"""
        llm = Groq(id="llama-3.1-8b-instant", api_key=os.getenv("GROQ_API_KEY"))
        agent = Agent(name="FallbackAgent", model=llm, instructions=[prompt])
        result = agent.run(query)
        return getattr(result, "content", None) or str(result)

    except Exception as e:
        return f"❌ Error in fallback reasoning: {str(e)}"

# -------------------------
# Router
# -------------------------
def process_query(query: str) -> str:
    structured_result = structured_query_tool(query)
    if structured_result:
        return structured_result
    return general_fallback_tool(query)

# -------------------------
# Local Test
# -------------------------
if __name__ == "__main__":
    test_queries = [
        "Tell me the total rent of all branches",
        "What is the average rent of all the branches in Islamabad?",
        "Give me a comparison of rents across cities",
        "list details of top 20 branches",
        "List all branches expiring in 2025",
        "What is the name of landlord of Lahore branches?",
        "list details of top 20 branches"
    ]

    for q in test_queries:
        print(f"\n❓ {q}")
        print(f"✅ {process_query(q)}")
