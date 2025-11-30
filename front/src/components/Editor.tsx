import React, { useRef, useEffect, useState } from 'react';
import MonacoEditor, { OnMount } from '@monaco-editor/react';
import type { editor } from 'monaco-editor';
import useProjectStore from '../state/useProjectStore';
import { compileTypst, fetchPdfFromUrl } from '../api/compiler';
import { debounce } from '../utils/debounce';

const Editor: React.FC = () => {
  const {
    files,
    selectedFileId,
    updateFileContent,
    setPdfSrc,
    setCompileStatus,
    setCompileError,
    setCompileWarnings,
    compileError,
  } = useProjectStore();

  const editorRef = useRef<editor.IStandaloneCodeEditor | null>(null);
  const decorationsRef = useRef<string[]>([]);
  const [isEditorReady, setIsEditorReady] = useState(false);

  const selectedFile = selectedFileId ? files[selectedFileId] : null;

  const handleCompile = async (source: string) => {
    setCompileStatus('compiling');
    setCompileError(null);
    setCompileWarnings([]);

    const result = await compileTypst(source);

    if (result.success) {
      setCompileStatus('success');
      
      if (result.warnings && result.warnings.length > 0) {
        setCompileWarnings(result.warnings);
      }

      if (result.output_base64) {
        setPdfSrc(`data:application/pdf;base64,${result.output_base64}`);
      } else if (result.output_url) {
        try {
          const base64Pdf = await fetchPdfFromUrl(result.output_url);
          setPdfSrc(base64Pdf);
        } catch (error) {
          setCompileStatus('error');
          setCompileError({
            message: 'Failed to fetch compiled PDF',
            type: 'fetch_error',
          });
        }
      }
    } else {
      setCompileStatus('error');
      setCompileError({
        message: result.error || 'Compilation failed',
        type: result.error_type || 'unknown_error',
        lineNumber: result.line_number,
        details: result.details,
      });
    }
  };

  const debouncedCompile = useRef(
    debounce((source: string) => {
      handleCompile(source);
    }, 500)
  ).current;

  const handleEditorChange = (value: string | undefined) => {
    if (!selectedFileId || value === undefined) return;
    updateFileContent(selectedFileId, value);
    debouncedCompile(value);
  };

  const handleEditorDidMount: OnMount = (editor) => {
    editorRef.current = editor;
    setIsEditorReady(true);
    console.log('Monaco Editor mounted successfully');
  };

  useEffect(() => {
    if (editorRef.current && compileError?.lineNumber) {
      const lineNumber = compileError.lineNumber;
      
      const newDecorations = editorRef.current.deltaDecorations(
        decorationsRef.current,
        [
          {
            range: {
              startLineNumber: lineNumber,
              startColumn: 1,
              endLineNumber: lineNumber,
              endColumn: 1,
            },
            options: {
              isWholeLine: true,
              className: 'errorLine',
              glyphMarginClassName: 'errorGlyph',
              overviewRuler: {
                color: '#ff0000',
                position: 4,
              },
              minimap: {
                color: '#ff0000',
                position: 2,
              },
            },
          },
        ]
      );
      
      decorationsRef.current = newDecorations;
    } else if (editorRef.current) {
      decorationsRef.current = editorRef.current.deltaDecorations(decorationsRef.current, []);
    }
  }, [compileError]);

  useEffect(() => {
    if (selectedFile && isEditorReady) {
      debouncedCompile(selectedFile.content);
    }
  }, [selectedFileId, isEditorReady]);

  if (!selectedFile) {
    return (
      <div className="flex-1 flex items-center justify-center bg-gray-900 text-gray-500">
        No file selected
      </div>
    );
  }

  return (
    <>
      <style>{`
        .errorLine {
          background: rgba(255, 0, 0, 0.15);
          border-left: 3px solid #ff0000;
        }
        .errorGlyph {
          background: #ff0000;
          width: 3px !important;
          margin-left: 3px;
        }
      `}</style>
      <div className="flex-1 flex flex-col">
        <div className="bg-gray-800 px-4 py-2 border-b border-gray-700 text-sm text-gray-300">
          {selectedFile.name}
        </div>
        <div className="flex-1 relative">
          <MonacoEditor
            height="100%"
            language="markdown"
            theme="vs-dark"
            value={selectedFile.content}
            onChange={handleEditorChange}
            onMount={handleEditorDidMount}
            loading={
              <div className="flex items-center justify-center h-full bg-gray-900 text-gray-400">
                <div className="flex flex-col items-center gap-3">
                  <div className="w-8 h-8 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
                  <p>Loading Editor...</p>
                </div>
              </div>
            }
            options={{
              minimap: { enabled: true },
              fontSize: 14,
              tabSize: 2,
              automaticLayout: true,
              scrollBeyondLastLine: false,
              wordWrap: 'on',
              padding: { top: 16, bottom: 16 },
            }}
          />
        </div>
      </div>
    </>
  );
};

export default Editor;