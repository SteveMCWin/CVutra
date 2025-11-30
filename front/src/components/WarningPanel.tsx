import React from 'react';
import useProjectStore from '../state/useProjectStore';

const WarningPanel: React.FC = () => {
  const { compileWarnings, dismissWarnings } = useProjectStore();

  if (compileWarnings.length === 0) return null;

  return (
    <div className="bg-yellow-900 border-b border-yellow-700 p-4">
      <div className="flex items-start gap-3">
        <span className="text-yellow-300 text-xl">⚠️</span>
        <div className="flex-1">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-yellow-200">Compilation Warnings</h3>
            <button
              onClick={dismissWarnings}
              className="text-xs px-2 py-1 bg-yellow-800 hover:bg-yellow-700 rounded"
            >
              Dismiss
            </button>
          </div>
          <ul className="mt-2 space-y-1">
            {compileWarnings.map((warning, index) => (
              <li key={index} className="text-sm text-yellow-100">
                • {warning}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
};

export default WarningPanel;