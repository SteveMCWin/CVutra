import React from 'react';
import useProjectStore from '../state/useProjectStore';

const PdfPreview: React.FC = () => {
  const { pdfSrc, compileStatus } = useProjectStore();

  return (
    <div className="flex-1 relative bg-gray-900">
      {compileStatus === 'compiling' && (
        <div className="absolute inset-0 flex items-center justify-center bg-gray-900 bg-opacity-75 z-10">
          <div className="flex flex-col items-center gap-3">
            <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
            <p className="text-gray-300">Compiling...</p>
          </div>
        </div>
      )}

      {pdfSrc && compileStatus !== 'compiling' ? (
        <embed
          src={pdfSrc}
          type="application/pdf"
          className="w-full h-full"
        />
      ) : compileStatus === 'idle' ? (
        <div className="flex items-center justify-center h-full text-gray-500">
          Start typing to see the preview
        </div>
      ) : null}
    </div>
  );
};

export default PdfPreview;