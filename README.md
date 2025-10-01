🏢 Rental Agreement Assistant
An AI-powered assistant for querying and analyzing rental agreements.
This system uses LLMs (Groq LLaMA models), Pinecone vector database, React frontend, and FastAPI backend to let users ask natural language questions about rental agreements, retrieve relevant contracts, and receive structured reasoning-based answers.
✨ Features
📄 Synthetic Rental Agreements Generator
Creates 1,000+ fake rental agreements in PDF format with metadata (CSV + JSON).
🧭 Query Interpreter Agent
Classifies queries into intents:
rent_retrieval
expiry_check
comparison
general_search
Extracts filters like city, branch, expiry, rent range.
🔍 Retrieval Agent
Embeds queries with Sentence-Transformers (MiniLM).
Fetches top-k relevant documents from Pinecone.
🧠 Reasoning Agent
Aggregates and reasons over retrieved agreements.
Generates structured, human-readable answers with reasoning steps.
⚡ Streaming Agent
Streams AI-generated answers token-by-token for real-time feedback.
🎨 React Frontend
Modern, responsive chat interface built with React and Tailwind CSS.
Real-time chat with step-by-step process indicators and typing animations.
🖥️ FastAPI Backend
RESTful API server with automatic documentation.
Handles query processing, agent orchestration, and CORS for frontend communication.
📂 Project Structure
```
rental_analyser_react/
├── frontend/                    # React frontend application
│   ├── src/
│   │   ├── components/          # React components
│   │   │   ├── ChatInterface.jsx
│   │   │   ├── MessageList.js
│   │   │   ├── UserMessage.jsx
│   │   │   ├── AssistantMessage.jsx
│   │   │   ├── SystemMessage.js
│   │   │   ├── TypingIndicator.js
│   │   │   ├── MessageInput.jsx
│   │   │   └── Header.jsx
│   │   ├── services/
│   │   │   └── api.jsx          # API communication
│   │   ├── App.jsx
│   │   ├── index.js
│   │   └── index.css
│   ├── package.json
│   ├── tailwind.config.js
│   └── README.md
│
├── backend/                     # FastAPI backend server
│   ├── main.py                  # FastAPI app entrypoint
│   ├── requirements.txt         # Backend dependencies
│   └── README.md
│
├── app/                         # Legacy Streamlit app (optional)
│   ├── app_ui.py               # UI logic with chat pipeline
│   └── chat_pipeline.py        # Main pipeline (interpret → retrieve → reason)
│
├── agents/                      # AI agents and processing logic
│   ├── data_ingestion.py
│   ├── query.py                 # Interprets queries
│   ├── retrieval.py             # Retrieves docs from Pinecone
│   ├── full_retrieval.py        # Full dataset retrieval
│   ├── reasoning.py             # Aggregates & reasons over data
│   ├── streaming.py             # Streams answers
│   ├── orchestrator.py          # Agent orchestration
│   └── rental_agent.py          # Custom rental processing tools
│
├── data/                        # Generated rental agreements
│   ├── rentals/                 # PDF rental agreements (1100+ files)
│   ├── rental_metadata.csv      # Metadata (CSV)
│   └── rental_metadata.json     # Metadata (JSON)
│
├── rental_docs.py               # Script to generate fake agreements
├── rental_team.py               # Team management utilities
├── requirements.txt             # Main Python dependencies
├── package.json                 # Root package.json (TypeScript config)
└── README.md                    # This file
```
⚙️ Installation

## Backend Setup

1️⃣ Clone the repo
```bash
git clone https://github.com/minaal-rizz/Rental-Analyser.git
cd rental-analyser
```

2️⃣ Create virtual environment
```bash
python3 -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows
```

3️⃣ Install Python dependencies
```bash
pip install -r requirements.txt
cd backend
pip install -r requirements.txt
cd ..
```

4️⃣ Set environment variables
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_groq_api_key
PINECONE_API_KEY=your_pinecone_api_key
```

## Frontend Setup

5️⃣ Install Node.js dependencies
```bash
cd frontend
npm install
cd ..
```
📊 Generate Rental Agreements
Run the generator script to create 1,100 fake agreements:
python rental_docs.py
Agreements are saved in: data/rentals/
Metadata is stored in:
data/rental_metadata.csv
data/rental_metadata.json
🚀 Run the Application

## Start the Backend Server
```bash
cd backend
python main.py
```
The API will be available at: http://localhost:8002

## Start the Frontend
```bash
cd frontend
npm start
```
The React app will open at: http://localhost:3000

## Alternative: Run Streamlit App (Legacy)
```bash
streamlit run app/app_ui.py
```
Open 👉 http://localhost:8501
Example Queries:
"Show me all agreements expiring in 2025"
"Which branch in Karachi has the highest rent?"
"List Lahore branches with yearly rent above 2M PKR."
🧩 Tech Stack

## Backend
- 🤖 **LLM**: Groq LLaMA 3.1
- 📦 **Vector DB**: Pinecone
- 🔑 **Embeddings**: Sentence-Transformers (MiniLM)
- 🚀 **API Framework**: FastAPI
- 🐍 **Language**: Python 3.8+

## Frontend
- ⚛️ **Framework**: React 18
- 🎨 **Styling**: Tailwind CSS
- 📡 **HTTP Client**: Axios
- 🛠️ **Build Tool**: Create React App

## Data Generation
- 🏗️ **Synthetic Data**: Faker + ReportLab
- 📄 **PDF Generation**: ReportLab
- 📊 **Data Processing**: Pandas, NumPy

## Legacy (Optional)
- 🎛️ **Streamlit**: Alternative UI (still available)
✅ Example Workflow

## React Frontend + FastAPI Backend

1. **User Input**: User types query in React chat interface
2. **API Request**: Frontend sends POST request to `/api/chat` endpoint
3. **Query Processing**: Backend processes through multiple agents:
   - 🧭 **Query Interpreter**: Analyzes intent and extracts filters
   - 🔍 **Retrieval Agent**: Finds relevant documents from Pinecone
   - 🧠 **Reasoning Agent**: Processes and analyzes the data
4. **Response**: Backend returns structured response with processing steps
5. **UI Update**: Frontend displays answer with step-by-step indicators

## Example Query Flow
**User enters**: "Which branch in Karachi has the highest rent?"

**Backend Processing**:
```json
{
  "intent": "comparison",
  "filters": {"city": "Karachi"},
  "query_type": "structured_aggregation",
  "retrieval_method": "custom_tools"
}
```

**Response**:
```json
{
  "answer": "The highest rent in Karachi is **Branch-87** with **PKR 4,500,000**.",
  "processing_steps": [
    {"step": "interpret", "status": "completed"},
    {"step": "route", "status": "completed"},
    {"step": "custom_tools", "status": "completed"}
  ],
  "query_type": "structured_aggregation",
  "retrieval_method": "custom_tools"
}
```

**Frontend Display**: Shows answer with processing indicators and reasoning steps.  
