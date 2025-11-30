import { CompileResponse } from '../types';

const API_BASE = '/api/compile';

export async function compileTypst(source: string): Promise<CompileResponse> {
  try {
    const response = await fetch(`${API_BASE}/typst`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        source,
        format: 'typst',
        output_format: 'pdf',
      }),
    });

    if (!response.ok) {
      const errorData = await response.json();
      return {
        success: false,
        error: errorData.error || 'Compilation failed',
        error_type: errorData.error_type || 'unknown_error',
        line_number: errorData.line_number,
        details: errorData.details,
      };
    }

    const data: CompileResponse = await response.json();
    return data;
  } catch (error) {
    return {
      success: false,
      error: error instanceof Error ? error.message : 'Network error',
      error_type: 'network_error',
    };
  }
}

export async function fetchPdfFromUrl(url: string): Promise<string> {
  const response = await fetch(url);
  const blob = await response.blob();
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onloadend = () => {
      if (typeof reader.result === 'string') {
        resolve(reader.result);
      } else {
        reject(new Error('Failed to convert PDF to base64'));
      }
    };
    reader.onerror = reject;
    reader.readAsDataURL(blob);
  });
}