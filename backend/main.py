from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import sys
import os
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Add parent directory to path to import agents
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Import the agents directly
from agents.query import interpret_query
from agents.retrieval import retrieve_agreements
from agents.full_retrieval import retrieve_all_agreements
from agents.reasoning import process_query_data
from agents.rental_agent import process_query as rental_agent_process

app = FastAPI(title="Rental Agreement Assistant API", version="1.0.0")

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    timestamp: Optional[str] = None

class ProcessingStep(BaseModel):
    step: str
    description: str
    status: str
    data: Optional[Dict[str, Any]] = None
    query_type: Optional[str] = None
    retrieval_method: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    content: Optional[str] = None
    status: str = "success"
    processing_steps: List[ProcessingStep] = []
    query_type: str = "general"
    retrieval_method: str = "top_k"
    total_docs_retrieved: int = 0

@app.get("/")
async def root():
    return {"message": "Rental Agreement Assistant API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "API is running"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Main chat endpoint that processes user queries about rental agreements.
    Returns detailed processing information including steps, query type, and retrieval method.
    """
    processing_steps = []
    
    try:
        # Step 1: Interpret query
        processing_steps.append(ProcessingStep(
            step="interpret",
            description="Analyzing query intent and extracting filters",
            status="processing"
        ))
        
        parsed = interpret_query(request.message)
        
        # Extract intent and filters from the parsed result
        parsed_content = parsed.get("parsed", {})
        print(f"DEBUG: parsed_content type: {type(parsed_content)}")
        print(f"DEBUG: parsed_content: {parsed_content}")
        
        if hasattr(parsed_content, 'content'):
            try:
                import json
                # Extract JSON from the content (remove markdown code blocks if present)
                content = parsed_content.content
                print(f"DEBUG: content: {content}")
                
                if '```json' in content:
                    content = content.split('```json')[1].split('```')[0].strip()
                elif '```' in content:
                    content = content.split('```')[1].split('```')[0].strip()
                
                print(f"DEBUG: cleaned content: {content}")
                parsed_json = json.loads(content)
                intent = parsed_json.get("intent", "general_search")
                filters = parsed_json.get("filters", {})
                print(f"DEBUG: parsed intent: {intent}, filters: {filters}")
            except (json.JSONDecodeError, AttributeError, KeyError) as e:
                print(f"DEBUG: JSON parsing error: {e}")
                intent = "general_search"
                filters = {}
        else:
            intent = parsed.get("intent", "general_search")
            filters = parsed.get("filters", {})
            print(f"DEBUG: fallback intent: {intent}, filters: {filters}")
        
        processing_steps[-1].status = "completed"
        processing_steps[-1].data = {"intent": intent, "filters": filters}
        
        # Step 2: Determine query type and retrieval method
        query_type = "general"
        retrieval_method = "top_k"
        use_custom_tools = False
        
        # BROAD QUERIES - Use custom tools with full dataset
        broad_intents = [
            "total_rent", "average_rent", "count", "highest_rent", "lowest_rent", 
            "expiry_check", "comparison", "list_all", "show_all", "all_agreements",
            "list_branches_city", "landlord_info"
        ]
        
        if intent in broad_intents:
            query_type = "structured_aggregation" if intent in ["total_rent", "average_rent", "count", "highest_rent", "lowest_rent", "expiry_check", "comparison"] else "full_retrieval"
            retrieval_method = "custom_tools"
            use_custom_tools = True
        else:
            query_type = "semantic_search"
            retrieval_method = "top_k"
        
        processing_steps.append(ProcessingStep(
            step="route",
            description=f"Routing to {query_type} with {retrieval_method}",
            status="completed",
            query_type=query_type,
            retrieval_method=retrieval_method
        ))
        
        # Step 3: Process query based on routing decision
        if use_custom_tools:
            # Use custom rental agent tools for broad queries
            processing_steps.append(ProcessingStep(
                step="custom_tools",
                description=f"Processing with custom tools for {intent}",
                status="processing"
            ))
            
            result = rental_agent_process(request.message)
            docs = []  # Custom tools handle their own data retrieval
            
            processing_steps[-1].status = "completed"
            processing_steps[-1].data = {"tool_used": "rental_agent", "intent": intent}
        else:
            # Use traditional retrieval + reasoning for narrow queries
            processing_steps.append(ProcessingStep(
                step="retrieve",
                description=f"Retrieving documents using {retrieval_method}",
                status="processing"
            ))
            
            docs = retrieve_agreements(query=request.message, top_k=200)
            
            processing_steps[-1].status = "completed"
            processing_steps[-1].data = {"doc_count": len(docs)}
            
            # Step 4: Process with reasoning
            processing_steps.append(ProcessingStep(
                step="reason",
                description="Processing with comprehensive analysis",
                status="processing"
            ))
            
            # Prepare comprehensive query result
            query_result = {
                "query": request.message,
                "intent": intent,
                "filters": filters,
                "docs": docs  # Pass all docs for comprehensive analysis
            }
            
            result = process_query_data(query_result)
            
            processing_steps[-1].status = "completed"
            processing_steps[-1].data = {"analysis_completed": True, "response_length": len(str(result))}
        
        # Extract the answer from the result
        if hasattr(result, 'content'):
            answer = result.content
        elif hasattr(result, 'output'):
            answer = result.output
        elif isinstance(result, str):
            answer = result
        else:
            answer = str(result)
        
        return ChatResponse(
            answer=answer,
            content=answer,
            status="success",
            processing_steps=processing_steps,
            query_type=query_type,
            retrieval_method=retrieval_method,
            total_docs_retrieved=len(docs)
        )
        
    except Exception as e:
        print(f"Error processing query: {e}")
        
        # Mark any in-progress steps as failed
        for step in processing_steps:
            if step.status == "processing":
                step.status = "failed"
        
        processing_steps.append(ProcessingStep(
            step="error",
            description=f"Error: {str(e)}",
            status="failed"
        ))
        
        raise HTTPException(
            status_code=500,
            detail=f"Error processing your request: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
