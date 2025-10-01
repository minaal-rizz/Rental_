import React, { useState, useRef } from 'react';

const MessageInput = ({ onSendMessage, disabled }) => {
    const [message, setMessage] = useState('');
    const textareaRef = useRef(null);

    const handleSubmit = (e) => {
        e.preventDefault();
        if (message.trim() && !disabled) {
            onSendMessage(message.trim());
            setMessage('');
            // Reset textarea height
            if (textareaRef.current) {
                textareaRef.current.style.height = 'auto';
            }
        }
    };

    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSubmit(e);
        }
    };

    const handleInputChange = (e) => {
        setMessage(e.target.value);

        // Auto-resize textarea
        if (textareaRef.current) {
            textareaRef.current.style.height = 'auto';
            textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 120)}px`;
        }
    };

    return ( <
        div className = "glass border-t border-white/20 p-6" >
        <
        form onSubmit = { handleSubmit }
        className = "flex space-x-4" >
        <
        div className = "flex-1" >
        <
        textarea ref = { textareaRef }
        value = { message }
        onChange = { handleInputChange }
        onKeyPress = { handleKeyPress }
        placeholder = { disabled ? "Processing your request..." : "Ask about rental agreements..." }
        disabled = { disabled }
        className = "w-full px-5 py-3 bg-white/80 backdrop-blur-sm border border-white/30 rounded-2xl focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none disabled:bg-white/50 disabled:cursor-not-allowed text-gray-800 placeholder-gray-500 shadow-lg transition-all duration-200"
        rows = "1"
        style = {
            { minHeight: '48px', maxHeight: '120px' } }
        /> <
        /div> <
        button type = "submit"
        disabled = {!message.trim() || disabled }
        className = "px-8 py-3 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-2xl hover:from-blue-600 hover:to-purple-700 focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:from-gray-400 disabled:to-gray-500 disabled:cursor-not-allowed transition-all duration-200 shadow-lg hover-lift font-medium" >
        {
            disabled ? ( <
                div className = "flex items-center space-x-2" >
                <
                div className = "w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" > < /div> <
                span > Sending < /span> <
                /div>
            ) : ( <
                div className = "flex items-center space-x-2" >
                <
                span > Send < /span> <
                svg className = "w-4 h-4"
                fill = "none"
                stroke = "currentColor"
                viewBox = "0 0 24 24" >
                <
                path strokeLinecap = "round"
                strokeLinejoin = "round"
                strokeWidth = { 2 }
                d = "M12 19l9 2-9-18-9 18 9-2zm0 0v-8" / >
                <
                /svg> <
                /div>
            )
        } <
        /button> <
        /form> <
        div className = "text-xs text-white/70 mt-3 text-center font-medium" >
        Press Enter to send, Shift + Enter
        for new line <
        /div> <
        /div>
    );
};

export default MessageInput;