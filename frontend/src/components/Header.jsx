import React from 'react';

const Header = () => {
  return (
    <header className="glass shadow-lg border-b border-white/20">
      <div className="container mx-auto px-6 py-6 max-w-6xl">
        <div className="flex items-center justify-between">
          {/* Left side - Logo and Title */}
          <div className="flex items-center space-x-4">
            <div className="text-4xl hover-lift">🏢</div>
            <div>
              <h1 className="text-2xl font-bold gradient-text">
                Rental Agreement Assistant
              </h1>
              <p className="text-sm text-white/80 font-medium">
                AI-powered assistant for analyzing rental agreements
              </p>
            </div>
          </div>

          {/* Right side - Status & Info */}
          <div className="hidden md:flex items-center space-x-4">
            <div className="flex items-center space-x-2 text-white/70">
              <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
              <span className="text-sm font-medium">Online</span>
            </div>
            <div className="text-white/60 text-sm">Powered by AI</div>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
