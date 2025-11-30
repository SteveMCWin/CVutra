import React from 'react';
import FileExplorer from './components/FileExplorer';
import Editor from './components/Editor';
import PdfPreview from './components/PdfPreview';
import ErrorPanel from './components/ErrorPanel';
import WarningPanel from './components/WarningPanel';

const App: React.FC = () => {
  return (
    <div className="h-screen w-screen overflow-hidden bg-gray-900 text-white flex flex-col">
      <header className="bg-gray-800 px-4 py-3 border-b border-gray-700">
        <h1 className="text-xl font-semibold">Typst IDE</h1>
      </header>
      
      <div className="flex-1 flex overflow-hidden">
        <div className="w-1/2 flex border-r border-gray-700">
          <FileExplorer />
          <div className="flex-1 flex flex-col">
            <Editor />
          </div>
        </div>
        
        <div className="w-1/2 flex flex-col bg-gray-800">
          <WarningPanel />
          <ErrorPanel />
          <PdfPreview />
        </div>
      </div>
    </div>
  );
};

export default App;