import React, { useState } from 'react';
import useProjectStore from '../state/useProjectStore';

const FileExplorer: React.FC = () => {
  const { files, selectedFileId, createFile, renameFile, deleteFile, selectFile } = useProjectStore();
  const [newFileName, setNewFileName] = useState('');
  const [isCreating, setIsCreating] = useState(false);
  const [renamingId, setRenamingId] = useState<string | null>(null);
  const [renameValue, setRenameValue] = useState('');

  const handleCreate = () => {
    if (newFileName.trim()) {
      const fileName = newFileName.endsWith('.typ') ? newFileName : `${newFileName}.typ`;
      createFile(fileName);
      setNewFileName('');
      setIsCreating(false);
    }
  };

  const handleRename = (id: string) => {
    if (renameValue.trim()) {
      const fileName = renameValue.endsWith('.typ') ? renameValue : `${renameValue}.typ`;
      renameFile(id, fileName);
      setRenamingId(null);
      setRenameValue('');
    }
  };

  const startRename = (id: string, currentName: string) => {
    setRenamingId(id);
    setRenameValue(currentName.replace('.typ', ''));
  };

  return (
    <div className="w-64 bg-gray-800 border-r border-gray-700 flex flex-col">
      <div className="p-3 border-b border-gray-700 flex items-center justify-between">
        <h2 className="text-sm font-semibold text-gray-300">FILES</h2>
        <button
          onClick={() => setIsCreating(true)}
          className="text-xs px-2 py-1 bg-blue-600 hover:bg-blue-700 rounded"
        >
          + New
        </button>
      </div>

      <div className="flex-1 overflow-y-auto">
        {isCreating && (
          <div className="p-2 border-b border-gray-700">
            <input
              type="text"
              value={newFileName}
              onChange={(e) => setNewFileName(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') handleCreate();
                if (e.key === 'Escape') {
                  setIsCreating(false);
                  setNewFileName('');
                }
              }}
              onBlur={handleCreate}
              placeholder="filename.typ"
              className="w-full px-2 py-1 text-sm bg-gray-700 border border-gray-600 rounded focus:outline-none focus:border-blue-500"
              autoFocus
            />
          </div>
        )}

        {Object.entries(files).map(([id, file]) => (
          <div
            key={id}
            className={`px-3 py-2 cursor-pointer border-b border-gray-700 hover:bg-gray-700 ${
              selectedFileId === id ? 'bg-gray-700' : ''
            }`}
          >
            {renamingId === id ? (
              <input
                type="text"
                value={renameValue}
                onChange={(e) => setRenameValue(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') handleRename(id);
                  if (e.key === 'Escape') {
                    setRenamingId(null);
                    setRenameValue('');
                  }
                }}
                onBlur={() => handleRename(id)}
                className="w-full px-2 py-1 text-sm bg-gray-600 border border-gray-500 rounded focus:outline-none focus:border-blue-500"
                autoFocus
              />
            ) : (
              <div className="flex items-center justify-between group">
                <span
                  onClick={() => selectFile(id)}
                  className="text-sm flex-1 truncate"
                >
                  {file.name}
                </span>
                <div className="hidden group-hover:flex gap-1">
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      startRename(id, file.name);
                    }}
                    className="text-xs px-1 text-gray-400 hover:text-white"
                  >
                    ✏️
                  </button>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      if (confirm(`Delete ${file.name}?`)) {
                        deleteFile(id);
                      }
                    }}
                    className="text-xs px-1 text-gray-400 hover:text-red-500"
                  >
                    🗑️
                  </button>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

export default FileExplorer;