# Rental Agreement Assistant - React Frontend

A modern React frontend for the Rental Agreement Assistant chatbot system.

## Features

- 🎨 Clean, modern chat interface with Tailwind CSS
- 💬 Real-time chat with step-by-step process indicators
- 📱 Fully responsive design
- ⚡ Typing animations and loading spinners
- 🔄 Auto-scrolling chat history
- 🎯 User-friendly message input with auto-resize
- 🚀 Fast and lightweight

## Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The app will open at [http://localhost:3000](http://localhost:3000)

## Configuration

### Backend API URL

The frontend connects to your backend API. By default, it expects the backend to be running on `http://localhost:8000`.

To change this, create a `.env` file in the frontend directory:

```env
REACT_APP_API_URL=http://your-backend-url:port
```

### Backend API Endpoint

The frontend expects your backend to have a `/api/chat` endpoint that accepts POST requests with the following format:

```json
{
  "message": "user query string",
  "timestamp": "2024-01-01T00:00:00.000Z"
}
```

And returns a response in this format:

```json
{
  "answer": "AI response content",
  "content": "Alternative response field",
  "status": "success"
}
```

## Project Structure

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── components/
│   │   ├── ChatInterface.js      # Main chat container
│   │   ├── MessageList.js        # Message display area
│   │   ├── UserMessage.js        # User message component
│   │   ├── AssistantMessage.js   # AI response component
│   │   ├── SystemMessage.js      # System/process messages
│   │   ├── TypingIndicator.js    # Loading animation
│   │   ├── MessageInput.js       # Input form
│   │   └── Header.js             # App header
│   ├── services/
│   │   └── api.js                # API communication
│   ├── App.js                    # Main app component
│   ├── index.js                  # React entry point
│   └── index.css                 # Global styles
├── package.json
├── tailwind.config.js
└── postcss.config.js
```

## Usage

1. **Start the app**: Run `npm start` to launch the development server
2. **Ask questions**: Type your rental agreement questions in the input field
3. **Watch the process**: See step-by-step indicators as your query is processed:
   - 🧭 Interpreting intent...
   - 🔍 Applying filters...
   - 📂 Retrieving documents from Pinecone...
   - 🤖 Reasoning with LLM...
   - ✅ Finalizing answer...
4. **View results**: Get AI-powered answers about rental agreements

## Example Queries

- "Show me all agreements expiring in 2025"
- "Which branch in Karachi has the highest rent?"
- "List Lahore branches with yearly rent above 2M PKR"
- "What's the total rent across all branches?"
- "Compare rents between different cities"

## Building for Production

```bash
npm run build
```

This creates an optimized build in the `build` folder.

## Technologies Used

- **React 18** - UI framework
- **Tailwind CSS** - Styling
- **Axios** - HTTP client
- **CSS Animations** - Loading indicators

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Development

The app uses React's development server with hot reloading. Any changes to the source code will automatically refresh the browser.

For production deployment, build the app and serve the static files from the `build` directory.
