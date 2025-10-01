import React, { useState, useRef, useEffect } from 'react';
import MessageList from './MessageList';
import MessageInput from './MessageInput';
import { sendMessage } from '../services/api';

const ChatInterface = () => {
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [currentStep, setCurrentStep] = useState('');
  const [processingSteps, setProcessingSteps] = useState([]);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const getStepEmoji = (step) => {
    switch (step) {
      case 'interpret': return '🧭';
      case 'route': return '🎯';
      case 'retrieve': return '📂';
      case 'reason': return '🤖';
      case 'error': return '❌';
      default: return '⚙️';
    }
  };

  const getQueryTypeColor = (queryType) => {
    switch (queryType) {
      case 'structured_aggregation': return 'bg-blue-100 text-blue-800';
      case 'full_retrieval': return 'bg-green-100 text-green-800';
      case 'semantic_search': return 'bg-purple-100 text-purple-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getRetrievalMethodIcon = (method) => {
    switch (method) {
      case 'full_dataset': return '🗃️';
      case 'top_k': return '🔍';
      default: return '📊';
    }
  };

  const handleSendMessage = async (messageText) => {
    if (!messageText.trim() || isLoading) return;

    // Add user message
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: messageText,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setIsLoading(true);
    setProcessingSteps([]);

    try {
      // Send actual request to backend
      const response = await sendMessage(messageText);

      // Add processing steps as system messages
      if (response.processing_steps && response.processing_steps.length > 0) {
        const stepMessages = response.processing_steps.map((step, index) => ({
          id: Date.now() + index,
          type: 'system',
          content: `${getStepEmoji(step.step)} ${step.description}`,
          timestamp: new Date(),
          isStep: true,
          stepData: step,
        }));

        setMessages((prev) => [...prev, ...stepMessages]);
        setProcessingSteps(response.processing_steps);
      }

      // Add the final answer with metadata
      const assistantMessage = {
        id: Date.now() + 1000,
        type: 'assistant',
        content: response.answer || response.content || 'No response received',
        timestamp: new Date(),
        metadata: {
          queryType: response.query_type,
          retrievalMethod: response.retrieval_method,
          totalDocsRetrieved: response.total_docs_retrieved,
          processingSteps: response.processing_steps,
        },
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);

      const errorMessage = {
        id: Date.now() + 2000,
        type: 'assistant',
        content:
          'Sorry, I encountered an error while processing your request. Please try again.',
        timestamp: new Date(),
        isError: true,
      };

      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
      setCurrentStep('');
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-200px)] glass rounded-2xl shadow-2xl border border-white/20 backdrop-blur-lg">
      <MessageList
        messages={messages}
        isLoading={isLoading}
        currentStep={currentStep}
      />
      <div ref={messagesEndRef} />
      <MessageInput onSendMessage={handleSendMessage} disabled={isLoading} />
    </div>
  );
};

export default ChatInterface;
