export interface FileData {
  name: string;
  content: string;
}

export interface CompileError {
  message: string;
  type: string;
  lineNumber?: number;
  details?: string;
}

export interface CompileResponse {
  success: boolean;
  output_base64?: string;
  output_url?: string;
  compile_time?: number;
  warnings?: string[];
  error?: string;
  error_type?: string;
  line_number?: number;
  details?: string;
}

export interface ProjectState {
  files: Record<string, FileData>;
  selectedFileId: string | null;
  pdfSrc: string | null;
  compileStatus: 'idle' | 'compiling' | 'success' | 'error';
  compileError: CompileError | null;
  compileWarnings: string[];
  
  createFile: (name: string) => void;
  renameFile: (id: string, newName: string) => void;
  deleteFile: (id: string) => void;
  selectFile: (id: string) => void;
  updateFileContent: (id: string, content: string) => void;
  setPdfSrc: (src: string | null) => void;
  setCompileStatus: (status: ProjectState['compileStatus']) => void;
  setCompileError: (error: CompileError | null) => void;
  setCompileWarnings: (warnings: string[]) => void;
  dismissWarnings: () => void;
}