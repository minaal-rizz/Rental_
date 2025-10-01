import React from 'react';
import UserMessage from './UserMessage';
import AssistantMessage from './AssistantMessage';
import SystemMessage from './SystemMessage';
import TypingIndicator from './TypingIndicator';

const MessageList = ({ messages, isLoading, currentStep }) => {
    return ( <
        div className = "flex-1 overflow-y-auto p-6 space-y-6" > {
            messages.length === 0 && ( <
                div className = "text-center text-white/80 mt-12" >
                <
                div className = "text-6xl mb-6 hover-lift" > 🏢 < /div> <
                h3 className = "text-2xl font-bold mb-4 gradient-text" >
                Welcome to Rental Agreement Assistant <
                /h3> <
                p className = "text-lg mb-8 text-white/70" >
                Ask me anything about rental agreements, such as:
                <
                /p> <
                div className = "mt-8 space-y-4 text-sm max-w-2xl mx-auto" >
                <
                div className = "glass rounded-2xl p-4 text-left hover-lift cursor-pointer transition-all duration-200 hover:bg-white/30" >
                <
                div className = "flex items-center space-x-3" >
                <
                div className = "text-2xl" > 📅 < /div> <
                div >
                <
                div className = "font-medium text-white" > "Show me all agreements expiring in 2025" < /div> <
                div className = "text-white/60 text-xs mt-1" > Get expiry information < /div> <
                /div> <
                /div> <
                /div> <
                div className = "glass rounded-2xl p-4 text-left hover-lift cursor-pointer transition-all duration-200 hover:bg-white/30" >
                <
                div className = "flex items-center space-x-3" >
                <
                div className = "text-2xl" > 🏆 < /div> <
                div >
                <
                div className = "font-medium text-white" > "Which branch in Karachi has the highest rent?" < /div> <
                div className = "text-white/60 text-xs mt-1" > Compare rental prices < /div> <
                /div> <
                /div> <
                /div> <
                div className = "glass rounded-2xl p-4 text-left hover-lift cursor-pointer transition-all duration-200 hover:bg-white/30" >
                <
                div className = "flex items-center space-x-3" >
                <
                div className = "text-2xl" > 📊 < /div> <
                div >
                <
                div className = "font-medium text-white" > "List Lahore branches with yearly rent above 2M PKR" < /div> <
                div className = "text-white/60 text-xs mt-1" > Filter by location and price < /div> <
                /div> <
                /div> <
                /div> <
                /div> <
                div className = "mt-8 text-white/50 text-sm" > 💡Tip: Be specific with your questions
                for better results <
                /div> <
                /div>
            )
        }

        {
            messages.map((message) => {
                switch (message.type) {
                    case 'user':
                        return <UserMessage key = { message.id }
                        message = { message }
                        />;
                    case 'assistant':
                        return <AssistantMessage key = { message.id }
                        message = { message }
                        />;
                    case 'system':
                        return <SystemMessage key = { message.id }
                        message = { message }
                        />;
                    default:
                        return null;
                }
            })
        }

        {
            isLoading && currentStep && ( <
                TypingIndicator currentStep = { currentStep }
                />
            )
        } <
        /div>
    );
};

export default MessageList;