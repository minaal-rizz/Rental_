import React, { useState } from 'react';

const AssistantMessage = ({ message }) => {
    const isError = message.isError;
    const [showMetadata, setShowMetadata] = useState(false);

    // Function to format the AI response with better structure
    const formatResponse = (content) => {
        if (!content) return content;

        // Split content by common patterns
        const lines = content.split('\n');
        const formattedLines = [];

        for (let i = 0; i < lines.length; i++) {
            const line = lines[i].trim();

            if (line.startsWith('###') || line.startsWith('##') || line.startsWith('#')) {
                // Headers
                formattedLines.push(
                    <div key={i} className="font-bold text-lg text-blue-600 mb-2 mt-4 first:mt-0">
                        {line.replace(/^#+\s*/, '')}
                    </div>
                );
            } else if (line.startsWith('-') || line.startsWith('*')) {
                // List items
                formattedLines.push(
                    <div key={i} className="flex items-start space-x-2 mb-1">
                        <span className="text-blue-500 mt-1">•</span>
                        <span className="text-gray-700">{line.replace(/^[-*]\s*/, '')}</span>
                    </div>
                );
            } else if (line.match(/^\d+\./)) {
                // Numbered lists
                formattedLines.push(
                    <div key={i} className="flex items-start space-x-2 mb-1">
                        <span className="text-blue-500 mt-1 font-medium">{line.match(/^\d+\./)[0]}</span>
                        <span className="text-gray-700">{line.replace(/^\d+\.\s*/, '')}</span>
                    </div>
                );
            } else if (line.includes('**') && line.split('**').length >= 3) {
                // Bold text
                const parts = line.split('**');
                formattedLines.push(
                    <div key={i} className="mb-2">
                        {parts.map((part, index) => 
                            index % 2 === 1 ? (
                                <strong key={index} className="font-semibold text-gray-800">{part}</strong>
                            ) : (
                                <span key={index} className="text-gray-700">{part}</span>
                            )
                        )}
                    </div>
                );
            } else if (line.trim() === '') {
                // Empty lines for spacing
                formattedLines.push(<div key={i} className="h-2"></div>);
            } else {
                // Regular text
                formattedLines.push(
                    <div key={i} className="text-gray-700 mb-2 leading-relaxed">
                        {line}
                    </div>
                );
            }
        }

        return formattedLines;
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

    const formatQueryType = (queryType) => {
        switch (queryType) {
            case 'structured_aggregation': return 'Structured Aggregation';
            case 'full_retrieval': return 'Full Retrieval';
            case 'semantic_search': return 'Semantic Search';
            default: return 'General';
        }
    };

    const formatRetrievalMethod = (method) => {
        switch (method) {
            case 'full_dataset': return 'Full Dataset';
            case 'top_k': return 'Top-K Similarity';
            default: return 'Unknown';
        }
    };

    return (
        <div className="flex justify-start assistant-message-enter">
            <div className="max-w-xs lg:max-w-2xl xl:max-w-4xl">
                <div className={`rounded-2xl px-5 py-4 shadow-lg hover-lift ${
                    isError 
                        ? 'bg-gradient-to-r from-red-50 to-red-100 border border-red-200 text-red-800' 
                        : 'bg-white/90 backdrop-blur-sm border border-white/30'
                }`}>
                    <div className="text-sm leading-relaxed">
                        {formatResponse(message.content)}
                    </div>
                    
                    {/* Metadata Section */}
                    {message.metadata && !isError && (
                        <div className="mt-4 pt-3 border-t border-gray-200/50">
                            <button
                                onClick={() => setShowMetadata(!showMetadata)}
                                className="text-xs text-gray-500 hover:text-gray-700 flex items-center space-x-1 transition-colors"
                            >
                                <span>{showMetadata ? '▼' : '▶'}</span>
                                <span>Processing Details</span>
                            </button>
                            
                            {showMetadata && (
                                <div className="mt-2 space-y-2 text-xs">
                                    <div className="flex flex-wrap gap-2">
                                        <span className={`px-2 py-1 rounded-full ${getQueryTypeColor(message.metadata.queryType)}`}>
                                            {formatQueryType(message.metadata.queryType)}
                                        </span>
                                        <span className="px-2 py-1 rounded-full bg-gray-100 text-gray-800">
                                            {getRetrievalMethodIcon(message.metadata.retrievalMethod)} {formatRetrievalMethod(message.metadata.retrievalMethod)}
                                        </span>
                                        <span className="px-2 py-1 rounded-full bg-orange-100 text-orange-800">
                                            📄 {message.metadata.totalDocsRetrieved} docs
                                        </span>
                                    </div>
                                    
                                    {message.metadata.processingSteps && message.metadata.processingSteps.length > 0 && (
                                        <div className="mt-2">
                                            <div className="text-gray-600 font-medium mb-1">Processing Steps:</div>
                                            <div className="space-y-1">
                                                {message.metadata.processingSteps.map((step, index) => (
                                                    <div key={index} className="flex items-center space-x-2 text-gray-600">
                                                        <span className="w-4 h-4 rounded-full bg-green-100 text-green-600 text-xs flex items-center justify-center">
                                                            ✓
                                                        </span>
                                                        <span>{step.description}</span>
                                                        {step.data && step.data.doc_count && (
                                                            <span className="text-gray-500">({step.data.doc_count} docs)</span>
                                                        )}
                                                    </div>
                                                ))}
                                            </div>
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>
                    )}
                </div>
                <div className="text-xs text-white/60 mt-2 font-medium">
                    {message.timestamp.toLocaleTimeString([], {
                        hour: '2-digit',
                        minute: '2-digit'
                    })}
                </div>
            </div>
        </div>
    );
};

export default AssistantMessage;