import React from 'react';

const TypingIndicator = ({ currentStep }) => {
    return ( <
        div className = "flex justify-start system-message-enter" >
        <
        div className = "max-w-md" >
        <
        div className = "bg-gradient-to-r from-blue-500/20 to-purple-500/20 border border-blue-300/30 text-blue-800 rounded-2xl px-5 py-3 shadow-lg backdrop-blur-sm" >
        <
        div className = "flex items-center space-x-3" >
        <
        div className = "text-sm font-medium" > { currentStep } < /div> <
        div className = "flex space-x-1" >
        <
        div className = "typing-indicator" > < /div> <
        div className = "typing-indicator" > < /div> <
        div className = "typing-indicator" > < /div> <
        /div> <
        /div> <
        /div> <
        /div> <
        /div>
    );
};

export default TypingIndicator;