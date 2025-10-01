import React from 'react';

const SystemMessage = ({ message }) => {
    const isStep = message.isStep;

    return ( <
            div className = "flex justify-center system-message-enter" >
            <
            div className = "max-w-md" >
            <
            div className = { `rounded-2xl px-5 py-3 shadow-lg ${
                    isStep 
                        ? 'bg-gradient-to-r from-blue-500/20 to-purple-500/20 border border-blue-300/30 text-blue-800 backdrop-blur-sm' 
                        : 'bg-white/60 text-gray-600 backdrop-blur-sm border border-white/30'
                }` } >
            <
            div className = "flex items-center justify-center space-x-3" >
            <
            div className = "text-sm font-medium" > { message.content } < /div> {
            isStep && ( <
                div className = "flex space-x-1" >
                <
                div className = "typing-indicator" > < /div> <
                div className = "typing-indicator" > < /div> <
                div className = "typing-indicator" > < /div> < /
                div >
            )
        } <
        /div> < /
        div > <
        /div> < /
        div >
);
};

export default SystemMessage;