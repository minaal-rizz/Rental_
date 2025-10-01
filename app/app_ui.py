# app.py 
import streamlit as st
import json
import sys
import os
import time

# Add parent directory to path to find agents module
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from agents.query import interpret_query
from agents.retrieval import retrieve_agreements
from agents.full_retrieval import retrieve_all_agreements
from agents.reasoning import process_query_data
from agents.rental_agent import process_query as rental_agent_process

st.set_page_config(page_title="Rental Agreement Assistant", layout="wide")
st.title("🏢 Rental Agreement Assistant")

# Sidebar for query examples
with st.sidebar:
    st.header("📝 Query Examples")
    st.write("**Structured Queries:**")
    st.code("Total rent in Lahore")
    st.code("Average rent across all branches")
    st.code("Count of branches in Karachi")
    st.code("Highest rent in Islamabad")
    
    st.write("**List Queries:**")
    st.code("List all branches expiring in 2025")
    st.code("Show all agreements in Lahore")
    
    st.write("**Comparison Queries:**")
    st.code("Compare rents between cities")
    st.code("Which city has highest average rent")

query = st.text_input("Ask a question about rental agreements:", placeholder="e.g., What is the total rent in Lahore?")

if query:
    # Progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Interpret query
        status_text.text("🔍 Analyzing query intent...")
        progress_bar.progress(20)
        
        parsed_result = interpret_query(query)
        intent_data = parsed_result.get("parsed", {})
        
        if hasattr(intent_data, 'content'):
            try:
                # Extract JSON from the content (remove markdown code blocks if present)
                content = intent_data.content
                if '```json' in content:
                    content = content.split('```json')[1].split('```')[0].strip()
                elif '```' in content:
                    content = content.split('```')[1].split('```')[0].strip()
                
                intent = json.loads(content)
            except (json.JSONDecodeError, AttributeError, KeyError):
                intent = {"intent": "general_search", "filters": {}}
        else:
            intent = {"intent": "general_search", "filters": {}}
        
        # Display parsed intent
        with st.expander("🔍 Query Analysis", expanded=False):
            st.json(intent)
        
        # Step 2: Retrieve documents
        status_text.text("📂 Retrieving documents...")
        progress_bar.progress(40)
        
        intent_type = intent.get("intent", "general_search")
        filters = intent.get("filters", {})
        
        # Determine processing method based on intent
        broad_intents = [
            "total_rent", "average_rent", "count", "highest_rent", "lowest_rent", 
            "expiry_check", "comparison", "list_all", "show_all", "all_agreements",
            "list_branches_city", "landlord_info"
        ]
        
        use_custom_tools = intent_type in broad_intents
        
        if use_custom_tools:
            # Step 3: Use custom tools for broad queries
            status_text.text("🔧 Processing with custom tools...")
            progress_bar.progress(70)
            
            result = rental_agent_process(query)
            docs = []  # Custom tools handle their own data retrieval
        else:
            # Step 3: Use traditional retrieval + reasoning for narrow queries
            status_text.text("📂 Retrieving documents...")
            progress_bar.progress(50)
            
            docs = retrieve_agreements(query, top_k=200)
            
            status_text.text("🧠 Processing with comprehensive analysis...")
            progress_bar.progress(70)
            
            query_result = {
                "query": query,
                "intent": intent_type,
                "filters": filters,
                "docs": docs
            }
            
            result = process_query_data(query_result)
        
        progress_bar.progress(100)
        status_text.text("✅ Analysis complete!")
        
        # Display results
        st.markdown("### 📊 Comprehensive Analysis")
        st.markdown(result)
        
        # Display metadata
        with st.expander("📈 Processing Details", expanded=False):
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Documents Retrieved", len(docs) if docs else "N/A (Custom Tools)")
            with col2:
                st.metric("Query Type", intent_type.replace("_", " ").title())
            with col3:
                st.metric("Processing Method", "Custom Tools" if use_custom_tools else "Top-K + Reasoning")
            with col4:
                st.metric("Filters Applied", len(filters))
            
            if filters:
                st.write("**Applied Filters:**")
                for key, value in filters.items():
                    st.write(f"- {key}: {value}")
        
        # Display sample data (only for non-custom-tool queries)
        if not use_custom_tools and docs and len(docs) > 0:
            with st.expander("📋 Sample Data", expanded=False):
                # Convert docs to displayable format
                display_docs = []
                for doc in docs[:10]:  # Show first 10
                    if hasattr(doc, 'metadata'):
                        meta = doc.metadata
                    else:
                        meta = doc
                    display_docs.append({
                        "Branch": meta.get("branch_name", "N/A"),
                        "City": meta.get("city", "N/A"),
                        "Yearly Rent": f"PKR {meta.get('yearly_rent', 0):,}",
                        "Landlord": meta.get("landlord", "N/A"),
                        "Expiry": meta.get("expiry_date", "N/A")
                    })
                
                st.table(display_docs)
                if len(docs) > 10:
                    st.write(f"... and {len(docs) - 10} more documents")
        elif use_custom_tools:
            with st.expander("📋 Processing Info", expanded=False):
                st.info("🔧 This query was processed using custom tools that handle full dataset retrieval and analysis internally.")
        
        st.success("✅ Query processed successfully!")
        
    except Exception as e:
        st.error(f"❌ Error processing query: {str(e)}")
        st.exception(e)
    
    finally:
        # Clear progress indicators
        time.sleep(1)
        progress_bar.empty()
        status_text.empty()





