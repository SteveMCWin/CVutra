import React from 'react';
import FileExplorer from './components/FileExplorer';
import Editor from './components/Editor';
import PdfPreview from './components/PdfPreview';
import ErrorPanel from './components/ErrorPanel';
import WarningPanel from './components/WarningPanel';
import AIChatPanel from './components/AiChatPanel';

const App: React.FC = () => {
  return (
    <div className="h-screen w-screen overflow-hidden bg-gray-900 text-white flex flex-col">
      <header className="bg-gray-800 px-4 py-3 border-b border-gray-700 flex-shrink-0">
        <h1 className="text-xl font-semibold">Typst IDE</h1>
      </header>
      
      <div className="flex-1 flex overflow-hidden min-h-0">
        {/* Left side: File Explorer + Editor + AI Panel */}
        <div className="w-1/2 flex border-r border-gray-700 min-h-0">
          <FileExplorer />
          <div className="flex-1 flex flex-col min-h-0 overflow-hidden">
            {/* Editor takes remaining space */}
            <div className="flex-1 flex flex-col min-h-0 overflow-hidden">
              <Editor />
            </div>
            {/* AI Panel with fixed/resizable height */}
            <AIChatPanel />
          </div>
        </div>
        
        {/* Right side: Warnings, Errors, PDF Preview */}
        <div className="w-1/2 flex flex-col bg-gray-800 min-h-0">
          <WarningPanel />
          <ErrorPanel />
          <PdfPreview />
        </div>
      </div>
    </div>
  );
};

export default App;