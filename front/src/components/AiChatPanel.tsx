import React, { useState, useRef, useCallback } from 'react';
import useProjectStore from '../state/useProjectStore';

interface OptimizeResponse {
  success: boolean;
  optimized_resume?: string;
  format?: string;
  preview_base64?: string;
  optimization_time?: number;
  compilation_time?: number;
  model_used?: string;
  changes_summary?: string;
  error?: string;
}

const AIChatPanel: React.FC = () => {
  const { files, selectedFileId, updateFileContent, setPdfSrc } = useProjectStore();
  
  const [mode, setMode] = useState<'job' | 'hackathon'>('job');
  const [posting, setPosting] = useState('');
  const [additionalMessage, setAdditionalMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [response, setResponse] = useState<OptimizeResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isExpanded, setIsExpanded] = useState(true);
  const [panelHeight, setPanelHeight] = useState(350);
  
  const isResizing = useRef(false);
  const startY = useRef(0);
  const startHeight = useRef(0);

  const selectedFile = selectedFileId ? files[selectedFileId] : null;

  const handleMouseDown = useCallback((e: React.MouseEvent) => {
    isResizing.current = true;
    startY.current = e.clientY;
    startHeight.current = panelHeight;
    document.body.style.cursor = 'ns-resize';
    document.body.style.userSelect = 'none';
    
    const handleMouseMove = (e: MouseEvent) => {
      if (!isResizing.current) return;
      const delta = startY.current - e.clientY;
      const newHeight = Math.min(Math.max(startHeight.current + delta, 150), 600);
      setPanelHeight(newHeight);
    };
    
    const handleMouseUp = () => {
      isResizing.current = false;
      document.body.style.cursor = '';
      document.body.style.userSelect = '';
      document.removeEventListener('mousemove', handleMouseMove);
      document.removeEventListener('mouseup', handleMouseUp);
    };
    
    document.addEventListener('mousemove', handleMouseMove);
    document.addEventListener('mouseup', handleMouseUp);
  }, [panelHeight]);

  const handleSubmit = async () => {
    if (!selectedFile) {
      setError('No file selected. Please select a file first.');
      return;
    }
    if (!posting.trim()) {
      setError('Please paste the job/hackathon posting.');
      return;
    }
    if (posting.length < 50) {
      setError('Posting must be at least 50 characters.');
      return;
    }
    if (selectedFile.content.length < 100) {
      setError('Resume must be at least 100 characters.');
      return;
    }

    setIsLoading(true);
    setError(null);
    setResponse(null);

    try {
      const res = await fetch('/api/ai/optimize-resume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          mode,
          posting: posting.trim(),
          current_resume: selectedFile.content,
          additional_message: additionalMessage.trim() || undefined,
        }),
      });

      const data: OptimizeResponse = await res.json();

      if (data.success && data.optimized_resume) {
        setResponse(data);
        if (selectedFileId) {
          updateFileContent(selectedFileId, data.optimized_resume);
        }
        if (data.preview_base64) {
          setPdfSrc(`data:application/pdf;base64,${data.preview_base64}`);
        }
      } else {
        setError(data.error || 'Optimization failed');
      }
    } catch (err) {
      setError('Network error. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div 
      className="border-t border-gray-700 bg-gray-800 flex flex-col flex-shrink-0"
      style={{ height: isExpanded ? panelHeight : 'auto' }}
    >
      {/* Resize Handle */}
      {isExpanded && (
        <div
          onMouseDown={handleMouseDown}
          className="h-1 bg-gray-700 hover:bg-blue-500 cursor-ns-resize transition-colors"
          title="Drag to resize"
        />
      )}
      
      {/* Header */}
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex items-center justify-between px-4 py-2 bg-gray-800 hover:bg-gray-750 transition-colors border-b border-gray-700"
      >
        <div className="flex items-center gap-2">
          <span className="text-lg">🤖</span>
          <span className="font-semibold text-sm text-gray-200">AI Resume Optimizer</span>
        </div>
        <span className="text-gray-400 text-xs">{isExpanded ? '▼' : '▲'}</span>
      </button>

      {isExpanded && (
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {/* Mode Selection */}
          <div>
            <label className="block text-xs font-medium text-gray-400 mb-2">Mode</label>
            <div className="flex gap-2">
              <button
                onClick={() => setMode('job')}
                className={`flex-1 px-3 py-2 text-sm rounded transition-colors ${
                  mode === 'job'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                }`}
              >
                💼 Job Application
              </button>
              <button
                onClick={() => setMode('hackathon')}
                className={`flex-1 px-3 py-2 text-sm rounded transition-colors ${
                  mode === 'hackathon'
                    ? 'bg-purple-600 text-white'
                    : 'bg-gray-700 text-gray-300 hover:bg-gray-600'
                }`}
              >
                🚀 Hackathon
              </button>
            </div>
          </div>

          {/* Job/Hackathon Posting */}
          <div>
            <label className="block text-xs font-medium text-gray-400 mb-2">
              {mode === 'job' ? 'Job Posting' : 'Hackathon Description'} *
            </label>
            <textarea
              value={posting}
              onChange={(e) => setPosting(e.target.value)}
              placeholder={`Paste the full ${mode === 'job' ? 'job description' : 'hackathon details'} here...`}
              className="w-full h-28 px-3 py-2 text-sm bg-gray-700 border border-gray-600 rounded resize-none focus:outline-none focus:border-blue-500 placeholder-gray-500"
              maxLength={10000}
            />
            <div className="text-xs text-gray-500 mt-1 text-right">
              {posting.length}/10000 chars
            </div>
          </div>

          {/* Additional Message */}
          <div>
            <label className="block text-xs font-medium text-gray-400 mb-2">
              Additional Context (optional)
            </label>
            <textarea
              value={additionalMessage}
              onChange={(e) => setAdditionalMessage(e.target.value)}
              placeholder="Any extra info: skills to highlight, specific experience..."
              className="w-full h-16 px-3 py-2 text-sm bg-gray-700 border border-gray-600 rounded resize-none focus:outline-none focus:border-blue-500 placeholder-gray-500"
              maxLength={2000}
            />
            <div className="text-xs text-gray-500 mt-1 text-right">
              {additionalMessage.length}/2000 chars
            </div>
          </div>

          {/* Current Resume Info */}
          <div className="text-xs text-gray-500 bg-gray-900 px-3 py-2 rounded">
            📄 Using: <span className="text-gray-300">{selectedFile?.name || 'No file selected'}</span>
            {selectedFile && (
              <span className="ml-2">({selectedFile.content.length} chars)</span>
            )}
          </div>

          {/* Error Display */}
          {error && (
            <div className="bg-red-900/50 border border-red-700 rounded px-3 py-2 text-sm text-red-200">
              ⚠️ {error}
            </div>
          )}

          {/* Success Response */}
          {response && response.success && (
            <div className="bg-green-900/50 border border-green-700 rounded px-3 py-2 space-y-2">
              <div className="flex items-center gap-2 text-green-200 text-sm font-medium">
                ✅ Resume Optimized!
              </div>
              {response.changes_summary && (
                <p className="text-xs text-green-100">{response.changes_summary}</p>
              )}
              <div className="flex gap-4 text-xs text-green-300">
                {response.optimization_time && (
                  <span>⏱️ {response.optimization_time.toFixed(2)}s</span>
                )}
                {response.model_used && <span>🧠 {response.model_used}</span>}
              </div>
            </div>
          )}

          {/* Submit Button */}
          <button
            onClick={handleSubmit}
            disabled={isLoading || !selectedFile}
            className={`w-full py-3 rounded font-medium text-sm transition-all ${
              isLoading || !selectedFile
                ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                : mode === 'job'
                ? 'bg-blue-600 hover:bg-blue-700 text-white'
                : 'bg-purple-600 hover:bg-purple-700 text-white'
            }`}
          >
            {isLoading ? (
              <span className="flex items-center justify-center gap-2">
                <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
                Optimizing...
              </span>
            ) : (
              `✨ Optimize for ${mode === 'job' ? 'Job' : 'Hackathon'}`
            )}
          </button>
        </div>
      )}
    </div>
  );
};

export default AIChatPanel;