import React, { useRef, useEffect } from 'react';
import MonacoEditor from '@monaco-editor/react';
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

  const handleEditorDidMount = (editor: editor.IStandaloneCodeEditor) => {
    editorRef.current = editor;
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
    if (selectedFile) {
      debouncedCompile(selectedFile.content);
    }
  }, [selectedFileId]);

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
      <div className="flex-1">
        <MonacoEditor
          height="100%"
          language="markdown"
          theme="vs-dark"
          value={selectedFile.content}
          onChange={handleEditorChange}
          onMount={handleEditorDidMount}
          options={{
            minimap: { enabled: true },
            fontSize: 14,
            tabSize: 2,
            automaticLayout: true,
            scrollBeyondLastLine: false,
            wordWrap: 'on',
          }}
        />
      </div>
    </>
  );
};

export default Editor;