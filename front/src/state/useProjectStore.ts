import { create } from 'zustand';
import type { ProjectState, FileData } from '../types/index';

const DEFAULT_CONTENT = `= Hello, Typst!

This is a simple Typst document.

== Features
- Beautiful typography
- Fast compilation
- Easy syntax

Try editing this document to see live updates!
`;

const useProjectStore = create<ProjectState>((set, get) => ({
  files: {
    'main.typ': {
      name: 'main.typ',
      content: DEFAULT_CONTENT,
    },
  },
  selectedFileId: 'main.typ',
  pdfSrc: null,
  compileStatus: 'idle',
  compileError: null,
  compileWarnings: [],

  createFile: (name: string) => {
    const id = name;
    set((state) => ({
      files: {
        ...state.files,
        [id]: { name, content: '' },
      },
      selectedFileId: id,
    }));
  },

  renameFile: (id: string, newName: string) => {
    const state = get();
    const file = state.files[id];
    if (!file) return;

    const newId = newName;
    const { [id]: removed, ...rest } = state.files;
    
    set({
      files: {
        ...rest,
        [newId]: { ...file, name: newName },
      },
      selectedFileId: state.selectedFileId === id ? newId : state.selectedFileId,
    });
  },

  deleteFile: (id: string) => {
    const state = get();
    const { [id]: removed, ...rest } = state.files;
    const fileIds = Object.keys(rest);
    
    set({
      files: rest,
      selectedFileId: state.selectedFileId === id 
        ? (fileIds.length > 0 ? fileIds[0] : null)
        : state.selectedFileId,
    });
  },

  selectFile: (id: string) => {
    set({ selectedFileId: id });
  },

  updateFileContent: (id: string, content: string) => {
    set((state) => ({
      files: {
        ...state.files,
        [id]: {
          ...state.files[id],
          content,
        },
      },
    }));
  },

  setPdfSrc: (src: string | null) => {
    set({ pdfSrc: src });
  },

  setCompileStatus: (status: ProjectState['compileStatus']) => {
    set({ compileStatus: status });
  },

  setCompileError: (error) => {
    set({ compileError: error });
  },

  setCompileWarnings: (warnings: string[]) => {
    set({ compileWarnings: warnings });
  },

  dismissWarnings: () => {
    set({ compileWarnings: [] });
  },
}));

export default useProjectStore;