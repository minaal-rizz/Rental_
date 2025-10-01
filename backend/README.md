# Rental Agreement Assistant - Backend API

FastAPI backend server for the Rental Agreement Assistant chatbot system.

## Features

- 🚀 FastAPI server with automatic API documentation
- 🔄 CORS enabled for frontend communication
- 🧠 Integration with existing chat pipeline
- 📊 Health check endpoint
- ⚡ Async request handling

## Installation

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
# or
venv\Scripts\activate     # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Make sure you have the main project dependencies installed in the parent directory:
```bash
cd ..
pip install -r requirements.txt
```

## Configuration

1. Create a `.env` file in the project root with your API keys:
```env
GROQ_API_KEY=your_groq_api_key
PINECONE_API_KEY=your_pinecone_api_key
```

## Running the Server

1. Start the FastAPI server:
```bash
cd backend
python main.py
```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## API Endpoints

### POST /api/chat
Main chat endpoint for processing rental agreement queries.

**Request:**
```json
{
  "message": "What is the average total of all branches?",
  "timestamp": "2024-01-01T00:00:00.000Z"
}
```

**Response:**
```json
{
  "answer": "The average total rent across all branches is PKR 2,450,000...",
  "content": "The average total rent across all branches is PKR 2,450,000...",
  "status": "success"
}
```

### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "message": "API is running"
}
```

## Integration

This backend integrates with the existing Python agents:
- `agents/query.py` - Query interpretation
- `agents/retrieval.py` - Document retrieval
- `agents/reasoning.py` - AI reasoning
- `agents/streaming.py` - Response streaming
- `app/chat_pipeline.py` - Main processing pipeline

## Development

The server uses FastAPI with automatic API documentation. Visit http://localhost:8000/docs to see the interactive API documentation.

## CORS Configuration

The server is configured to accept requests from:
- http://localhost:3000 (React development server)

To add more origins, modify the `allow_origins` list in `main.py`.
