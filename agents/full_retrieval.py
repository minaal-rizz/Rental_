# # full_retrieval.py

# # agents/full_retrieval_agent.py

# """
# Full Retrieval Agent
# --------------------
# This module defines an agent that retrieves ALL rental agreements (not limited by top_k).
# Useful for queries that require global aggregation or filtering across the entire dataset.

# Examples:
# - "List all branches expiring in 2025"
# - "What is the total rent across all 1100 branches?"
# - "Find me the yearly rentals of all branches in Lahore"
# """

# import os
# import json
# from typing import List, Dict, Any
# from dotenv import load_dotenv
# from agno.agent import Agent
# from agno.models.groq import Groq

# load_dotenv()

# # -------------------------
# # Load Full Dataset (JSON Metadata)
# # -------------------------
# DATA_FILE = os.path.join("data", "rental_metadata.json")

# if not os.path.exists(DATA_FILE):
#     raise FileNotFoundError(f"❌ Metadata file not found at {DATA_FILE}")

# with open(DATA_FILE, "r", encoding="utf-8") as f:
#     ALL_DOCS: List[Dict[str, Any]] = json.load(f)


# # -------------------------
# # Retrieval Function (All Docs)
# # -------------------------
# def retrieve_all_agreements(filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
#     """
#     Retrieve ALL rental agreements from metadata storage.

#     Args:
#         filters (dict, optional): Filters for retrieval. Possible keys:
#             - "city": str -> filter by city
#             - "min_rent": int -> filter by minimum yearly rent
#             - "max_rent": int -> filter by maximum yearly rent
#             - "expiry_year": int -> filter by expiry year

#     Returns:
#         List[Dict[str, Any]]: Filtered or complete list of rental agreements.
#     """
#     results = ALL_DOCS

#     if filters:
#         if "city" in filters:
#             results = [d for d in results if d["city"].lower() == filters["city"].lower()]
#         if "min_rent" in filters:
#             results = [d for d in results if d["yearly_rent"] >= filters["min_rent"]]
#         if "max_rent" in filters:
#             results = [d for d in results if d["yearly_rent"] <= filters["max_rent"]]
#         if "expiry_year" in filters:
#             results = [
#                 d for d in results
#                 if str(d["expiry_date"]).startswith(str(filters["expiry_year"]))
#             ]

#     return results


# # -------------------------
# # Full Retrieval Agent
# # -------------------------
# full_retrieval_agent = Agent(
#     name="FullRetrievalAgent",
#     model=Groq(
#         id="deepseek-r1-distill-llama-70b",
#         api_key=os.getenv("GROQ_API_KEY")
#     ),
#     description=(
#         "Agent for retrieving ALL rental agreements (not limited by top_k). "
#         "Useful for queries involving the entire dataset or requiring aggregation."
#     ),
#     instructions=[
#         "Use this agent when the query explicitly asks for ALL documents "
#         "or requires global aggregation (e.g., total rent, all branches, etc.).",
#         "Always return results in a structured, human-readable format "
#         "(tables, lists, or summaries).",
#         "Include reasoning steps in the response where appropriate."
#     ],
# )

# # Attach tool
# full_retrieval_agent.tools = [retrieve_all_agreements]


# # # -------------------------
# # # Test Script (Manual Run)
# # # -------------------------
# # if __name__ == "__main__":
# #     # Example query: All branches in Lahore
# #     filters = {"city": "Lahore"}
# #     docs = retrieve_all_agreements(filters)

# #     print(f"✅ Retrieved {len(docs)} agreements in Lahore")
# #     for d in docs[:10]:  # Preview only first 10 for brevity
# #         print(f"{d['branch_name']} | {d['city']} | PKR {d['yearly_rent']:,}")




#agents/full_retrieval.py


# import os
# import json
# from dotenv import load_dotenv
# from agno.agent import Agent
# from agno.models.groq import Groq

# load_dotenv()

# # -------------------------
# # Load Full Dataset (JSON Metadata)
# # -------------------------
# DATA_FILE = os.path.join("data", "rental_metadata.json")

# with open(DATA_FILE, "r", encoding="utf-8") as f:
#     ALL_DOCS = json.load(f)


# # -------------------------
# # Retrieval Function (All Docs)
# # -------------------------
# def retrieve_all_agreements(filters: dict = None):
#     """
#     Retrieve ALL rental agreements from metadata storage.
#     Optionally filter by city, rent range, expiry, etc.
#     """
#     results = ALL_DOCS

#     if filters:
#         if "city" in filters:
#             results = [d for d in results if d["city"].lower() == filters["city"].lower()]
#         if "min_rent" in filters:
#             results = [d for d in results if d["yearly_rent"] >= filters["min_rent"]]
#         if "max_rent" in filters:
#             results = [d for d in results if d["yearly_rent"] <= filters["max_rent"]]
#         if "expiry_year" in filters:
#             results = [d for d in results if d["expiry_date"].startswith(str(filters["expiry_year"]))]

#     return results


# # -------------------------
# # Full Retrieval Agent
# # -------------------------
# full_retrieval_agent = Agent(
#     name="FullRetrievalAgent",
#     model=Groq(id="llama-3.1-8b-instant", api_key=os.getenv("GROQ_API_KEY")),
#     description="Retrieves ALL rental agreements (not limited by top_k) and applies filters.",
#     instructions=[
#         "Use this agent when the query asks for ALL documents or requires full aggregation.",
#         "Example queries: 'all branches', 'total rent', 'agreements expiring in 2025', 'all branches in Lahore/Karachi/Islamabad/etc.', 'all branches in Pakistan', 'average rent of branches', 'all landlord names'.",
#         "The tool returns the complete dataset or filtered dataset.",
#         "Return results in a structured, human-readable format (tables, lists, summaries)."
#     ],
# )

# # Attach tool
# full_retrieval_agent.tools = [retrieve_all_agreements]



# # -------------------------
# # #Test Script
# # -------------------------
# if __name__ == "__main__":
#     # Example query: All Lahore branches
#     filters = {"city": "Lahore"}
#     docs = retrieve_all_agreements(filters)

#     print(f"Retrieved {len(docs)} agreements in Lahore")
#     for d in docs[:50]:  # show only first 50
#         print(d)








'''working'''

# """
# agents/full_retrieval.py

# Load all rental agreements metadata and provide full-retrieval functionality.
# Supports optional filtering by city, yearly rent, expiry year, and branch name.
# """

# import os
# import json
# from dotenv import load_dotenv
# from agno.agent import Agent
# from agno.models.groq import Groq

# load_dotenv()

# # -------------------------
# # Load Full Dataset (JSON Metadata)
# # -------------------------
# DATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "rental_metadata.json")

# try:
#     with open(DATA_FILE, "r", encoding="utf-8") as f:
#         ALL_DOCS = json.load(f)
# except FileNotFoundError:
#     print(f"❌ Metadata file not found: {DATA_FILE}")
#     ALL_DOCS = []

# # -------------------------
# # Retrieval Function (All Docs)
# # -------------------------
# def retrieve_all_agreements(filters: dict = None):
#     """
#     Retrieve ALL rental agreements from metadata storage.
#     Optionally filter by city, rent range, expiry year, branch name.
#     """
#     results = ALL_DOCS

#     if filters:
#         city = filters.get("city")
#         min_rent = filters.get("rent", {}).get("min") or filters.get("min_rent")
#         max_rent = filters.get("rent", {}).get("max") or filters.get("max_rent")
#         expiry_year = filters.get("expiry_year")
#         branch_name = filters.get("branch_name")

#         def safe_str(val):
#             return str(val).lower() if val else ""

#         filtered = []
#         for d in results:
#             if city and safe_str(d.get("city")) != city.lower():
#                 continue
#             if branch_name and safe_str(d.get("branch_name")) != branch_name.lower():
#                 continue
#             rent = d.get("yearly_rent")
#             if min_rent is not None and rent is not None and rent < min_rent:
#                 continue
#             if max_rent is not None and rent is not None and rent > max_rent:
#                 continue
#             expiry = d.get("expiry_date")
#             if expiry_year and expiry and not str(expiry).startswith(str(expiry_year)):
#                 continue
#             filtered.append(d)
#         results = filtered

#     return results

# # -------------------------
# # Full Retrieval Agent
# # -------------------------
# full_retrieval_agent = Agent(
#     name="FullRetrievalAgent",
#     model=Groq(id="llama-3.1-8b-instant", api_key=os.getenv("GROQ_API_KEY")),
#     description="Retrieves ALL rental agreements (not limited by top_k) and applies filters.",
#     instructions=[
#         "Use this agent when the query asks for ALL documents or requires full aggregation.",
#         "Example queries: 'all branches', 'total rent', 'agreements expiring in 2025', "
#         "'all branches in Lahore/Karachi/Islamabad/etc.', 'all branches in Pakistan', 'average rent of branches', 'all landlord names'.",
#         "The tool returns the complete dataset or filtered dataset.",
#         "Return results in a structured, human-readable format (tables, lists, summaries)."
#     ],
# )

# # Attach retrieval function as tool
# full_retrieval_agent.tools = [retrieve_all_agreements]

# # -------------------------
# # Test Script
# # -------------------------
# if __name__ == "__main__":
#     test_filters = {"city": "Lahore", "rent": {"min": 1000000}}
#     docs = retrieve_all_agreements(test_filters)
#     print(f"📂 Retrieved {len(docs)} agreements in Lahore with rent >= 1,000,000")
#     for d in docs[:50]:  # preview first 50
#         print(d)




'''try'''

"""
agents/full_retrieval.py

Full Retrieval Agent for Rental Agreements (Pinecone-based)

- Retrieves all agreements (chunked embeddings) from Pinecone.
- Supports optional semantic filtering using query + metadata filters.
- PDFs are already chunked & embedded in Pinecone → no local JSON needed.
"""

import os
import json
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
from pinecone import Pinecone

from dotenv import load_dotenv

load_dotenv()

# -------------------------
# Setup Pinecone
# -------------------------
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
INDEX_NAME = os.getenv("PINECONE_INDEX", "rental-agreements")

if not PINECONE_API_KEY:
    raise ValueError("❌ PINECONE_API_KEY not set in environment.")

pc = Pinecone(api_key=PINECONE_API_KEY)

if INDEX_NAME not in [idx["name"] for idx in pc.list_indexes()]:
    raise ValueError(f"❌ Pinecone index '{INDEX_NAME}' not found.")

index = pc.Index(INDEX_NAME)
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# -------------------------
# Load JSON metadata for landlord information
# -------------------------
JSON_METADATA_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "rental_metadata.json")

try:
    with open(JSON_METADATA_FILE, "r", encoding="utf-8") as f:
        JSON_METADATA = json.load(f)
    # Create a lookup dictionary by branch_name for quick access
    BRANCH_LOOKUP = {item["branch_name"]: item for item in JSON_METADATA}
    print(f"✅ Loaded {len(JSON_METADATA)} rental agreements with landlord data")
except FileNotFoundError:
    print(f"❌ JSON metadata file not found: {JSON_METADATA_FILE}")
    JSON_METADATA = []
    BRANCH_LOOKUP = {}

# -------------------------
# Retrieval Functions
# -------------------------
def retrieve_all_agreements(filters: Dict[str, Any] = None, k: int = 1100):
    """
    Retrieve agreements from Pinecone and enrich with landlord data from JSON.
    - If filters exist, build semantic query with them.
    - Otherwise return all (k chunks).
    - Enriches each document with landlord information from JSON metadata.
    """
    if not filters:
        # Return all documents by querying with a zero vector
        vector = [0.0] * 384  # MiniLM embeddings are 384-dimensional
        results = index.query(
            vector=vector,
            top_k=k,
            include_metadata=True
        )
        matches = results["matches"]
    else:
        # Build semantic query string
        query_parts = []
        if "city" in filters:
            query_parts.append(f"city: {filters['city']}")        
        if "branch_name" in filters:
            query_parts.append(f"branch: {filters['branch_name']}")
        if "expiry_year" in filters:
            query_parts.append(f"expiry year: {filters['expiry_year']}")
        if "rent" in filters:
            r = filters["rent"]
            min_r = r.get("min", "")
            max_r = r.get("max", "")
            query_parts.append(f"rent between {min_r} and {max_r}")

        query = " ; ".join(query_parts)

        # Encode query and search
        query_embedding = embedder.encode(query).tolist()
        results = index.query(
            vector=query_embedding,
            top_k=k,
            include_metadata=True
        )
        matches = results["matches"]
    
    # Enrich with landlord data from JSON
    enriched_matches = []
    for match in matches:
        branch_name = match["metadata"].get("branch_name")
        if branch_name and branch_name in BRANCH_LOOKUP:
            # Add landlord and other missing fields from JSON
            json_data = BRANCH_LOOKUP[branch_name]
            match["metadata"]["landlord"] = json_data.get("landlord", "N/A")
            match["metadata"]["agreement_start"] = json_data.get("agreement_start", "N/A")
            match["metadata"]["duration_years"] = json_data.get("duration_years", "N/A")
        else:
            # Fallback if branch not found in JSON
            match["metadata"]["landlord"] = "N/A"
            match["metadata"]["agreement_start"] = "N/A"
            match["metadata"]["duration_years"] = "N/A"
        
        enriched_matches.append(match)
    
    return enriched_matches


# -------------------------
# Test
# -------------------------
if __name__ == "__main__":
    test_filters = {"city": "Lahore", "rent": {"min": 1000000}}
    docs = retrieve_all_agreements(test_filters)
    print(f"📂 Retrieved {len(docs)} chunks from Pinecone")
    for d in docs[:3]:
        print(f"Branch: {d['metadata'].get('branch_name', 'N/A')} | "
            f"City: {d['metadata'].get('city', 'N/A')} | "
            f"Landlord: {d['metadata'].get('landlord', 'N/A')} | "
            f"Expiry Date: {d['metadata'].get('expiry_date', 'N/A')} | "
            f"Yearly Rent: {d['metadata'].get('yearly_rent', 'N/A')} | "
            f"Score: {d.get('score', 'N/A')}")
        print("---")
