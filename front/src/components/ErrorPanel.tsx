import React from 'react';
import useProjectStore from '../state/useProjectStore';

const ErrorPanel: React.FC = () => {
  const { compileError } = useProjectStore();

  if (!compileError) return null;

  return (
    <div className="bg-red-900 border-b border-red-700 p-4">
      <div className="flex items-start gap-3">
        <span className="text-red-300 text-xl">⚠️</span>
        <div className="flex-1">
          <h3 className="font-semibold text-red-200">Compilation Error</h3>
          <p className="text-sm text-red-100 mt-1">{compileError.message}</p>
          {compileError.lineNumber && (
            <p className="text-xs text-red-200 mt-1">Line {compileError.lineNumber}</p>
          )}
          {compileError.details && (
            <pre className="text-xs text-red-100 mt-2 bg-red-950 p-2 rounded overflow-x-auto">
              {compileError.details}
            </pre>
          )}
        </div>
      </div>
    </div>
  );
};

export default ErrorPanel;