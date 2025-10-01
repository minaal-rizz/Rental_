import React from 'react';

const UserMessage = ({ message }) => {
    return (
        <div className="flex justify-end user-message-enter">
            <div className="max-w-xs lg:max-w-md xl:max-w-lg">
                <div className="bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-2xl px-5 py-3 shadow-lg hover-lift">
                    <p className="text-sm whitespace-pre-wrap font-medium leading-relaxed">
                        {message.content}
                    </p>
                </div>
                <div className="text-xs text-white/60 mt-2 text-right font-medium">
                    {message.timestamp.toLocaleTimeString([], {
                        hour: '2-digit',
                        minute: '2-digit'
                    })}
                </div>
            </div>
        </div>
    );
};

export default UserMessage;