import { useState, useCallback } from 'react';
import * as api from '../lib/api';

/**
 * useJobFiles Hook — manages loaded files, folders, open tabs, active file, and saving.
 */
export default function useJobFiles() {
  const [files, setFiles] = useState({});
  const [emptyFolders, setEmptyFolders] = useState([]);
  const [unsavedFiles, setUnsavedFiles] = useState(new Set());
  const [openFiles, setOpenFiles] = useState([]);
  const [activeFile, setActiveFile] = useState(null);
  const [isSaving, setIsSaving] = useState(false);

  // Load files from external API or WebSocket
  const loadFiles = useCallback((newFiles) => {
    setFiles(newFiles || {});
    setUnsavedFiles(new Set());
    setEmptyFolders([]);

    const filenames = Object.keys(newFiles || {});
    if (filenames.length === 0) {
      setOpenFiles([]);
      setActiveFile(null);
      return;
    }

    const priority = (path) => {
      if (path.endsWith('.liquid') && path.startsWith('sections/')) return 0;
      if (path.endsWith('.css') && path.startsWith('assets/')) return 1;
      if (path.endsWith('.json') && path.startsWith('schema/')) return 2;
      if (path.endsWith('.js') && path.startsWith('assets/')) return 3;
      if (path.endsWith('.liquid')) return 4;
      return 10;
    };

    const sorted = [...filenames].sort((a, b) => priority(a) - priority(b));
    const tabsToOpen = sorted.filter((p) => priority(p) < 5).slice(0, 4);
    const initialTabs = tabsToOpen.length > 0 ? tabsToOpen : [sorted[0]];

    setOpenFiles(initialTabs);
    setActiveFile(initialTabs[0]);
  }, []);

  // Update content of a file during editing
  const setFileContent = useCallback((filename, newContent) => {
    setFiles((prev) => ({
      ...prev,
      [filename]: newContent
    }));
    setUnsavedFiles((prev) => {
      const next = new Set(prev);
      next.add(filename);
      return next;
    });
  }, []);

  // Open a file tab in the editor
  const openFile = useCallback((filename) => {
    setOpenFiles((prev) => {
      if (prev.includes(filename)) return prev;
      return [...prev, filename];
    });
    setActiveFile(filename);
  }, []);

  // Close a file tab
  const closeFile = useCallback((filename) => {
    setOpenFiles((prev) => {
      const next = prev.filter((f) => f !== filename);
      // Adjust active file if currently active tab is closed
      if (activeFile === filename) {
        setActiveFile(next.length > 0 ? next[next.length - 1] : null);
      }
      return next;
    });
  }, [activeFile]);

  // Create a new folder on the frontend
  const createFolder = useCallback((folderPath) => {
    const cleanPath = folderPath.trim().replace(/\/+$/, ''); // Remove trailing slashes
    if (!cleanPath) return false;
    
    setEmptyFolders((prev) => {
      if (prev.includes(cleanPath)) return prev;
      return [...prev, cleanPath];
    });
    return true;
  }, []);

  // Create a new file on the frontend
  const createFile = useCallback((filePath) => {
    const cleanPath = filePath.trim();
    if (!cleanPath || files[cleanPath] !== undefined) return false;

    // Determine basic starting content based on extension
    let initialContent = '';
    if (cleanPath.endsWith('.liquid')) {
      initialContent = '{%- comment -%}\n  New Shopify Liquid Component\n{%- endcomment -%}\n\n<div class="new-component">\n  <!-- Enter code here -->\n</div>\n\n{% schema %}\n{\n  "name": "New Component",\n  "settings": []\n}\n{% endschema %}';
    } else if (cleanPath.endsWith('.css')) {
      initialContent = '/* New stylesheet */\n.new-component {\n  display: block;\n}';
    } else if (cleanPath.endsWith('.json')) {
      initialContent = '{\n  "name": "Custom Config",\n  "settings": []\n}';
    }

    setFiles((prev) => ({
      ...prev,
      [cleanPath]: initialContent
    }));

    // Mark as unsaved
    setUnsavedFiles((prev) => {
      const next = new Set(prev);
      next.add(cleanPath);
      return next;
    });

    // Automatically open the new file in editor tabs
    openFile(cleanPath);
    return true;
  }, [files, openFile]);

  // Delete a file
  const deleteFile = useCallback((filePath) => {
    setFiles((prev) => {
      const next = { ...prev };
      delete next[filePath];
      return next;
    });
    setUnsavedFiles((prev) => {
      const next = new Set(prev);
      next.delete(filePath);
      return next;
    });
    closeFile(filePath);
  }, [closeFile]);

  // Delete a folder (and any files nested inside it)
  const deleteFolder = useCallback((folderPath) => {
    const cleanPath = folderPath.trim().replace(/\/+$/, '');
    
    // Remove from empty folders list
    setEmptyFolders((prev) => prev.filter((f) => f !== cleanPath && !f.startsWith(`${cleanPath}/`)));
    
    // Find all files nested under this folder path
    setFiles((prev) => {
      const next = { ...prev };
      Object.keys(next).forEach((filePath) => {
        if (filePath.startsWith(`${cleanPath}/`)) {
          delete next[filePath];
          closeFile(filePath);
        }
      });
      return next;
    });
  }, [closeFile]);

  // Save edits back to backend model
  const saveToServer = useCallback(async (jobId) => {
    if (!jobId) return null;
    setIsSaving(true);
    try {
      const response = await api.saveToModel(jobId, files);
      
      // Clear unsaved markers
      setUnsavedFiles(new Set());
      return response;
    } catch (error) {
      console.error('Error saving edits to model:', error);
      throw error;
    } finally {
      setIsSaving(false);
    }
  }, [files]);

  // Rename a file
  const renameFile = useCallback((oldPath, newPath) => {
    const cleanOld = oldPath.trim();
    const cleanNew = newPath.trim();
    if (!cleanNew || cleanNew === cleanOld) return false;
    if (files[cleanNew] !== undefined) return false;

    setFiles((prev) => {
      const next = { ...prev };
      next[cleanNew] = next[cleanOld] || '';
      delete next[cleanOld];
      return next;
    });

    setUnsavedFiles((prev) => {
      const next = new Set(prev);
      if (next.has(cleanOld)) {
        next.delete(cleanOld);
        next.add(cleanNew);
      }
      return next;
    });

    setOpenFiles((prev) => prev.map((f) => (f === cleanOld ? cleanNew : f)));

    setActiveFile((prev) => (prev === cleanOld ? cleanNew : prev));
    return true;
  }, [files]);

  // Rename a folder
  const renameFolder = useCallback((oldPath, newPath) => {
    const cleanOld = oldPath.trim().replace(/\/+$/, '');
    const cleanNew = newPath.trim().replace(/\/+$/, '');
    if (!cleanNew || cleanNew === cleanOld) return false;

    // Check if new path already exists
    const exists = Object.keys(files).some((f) => f.startsWith(`${cleanNew}/`) || f === cleanNew) ||
                   emptyFolders.some((f) => f.startsWith(`${cleanNew}/`) || f === cleanNew);
    if (exists) return false;

    setFiles((prev) => {
      const next = { ...prev };
      Object.keys(next).forEach((filePath) => {
        if (filePath.startsWith(`${cleanOld}/`)) {
          const relative = filePath.substring(cleanOld.length);
          const newFilePath = `${cleanNew}${relative}`;
          next[newFilePath] = next[filePath];
          delete next[filePath];
        }
      });
      return next;
    });

    setUnsavedFiles((prev) => {
      const next = new Set(prev);
      prev.forEach((filePath) => {
        if (filePath.startsWith(`${cleanOld}/`)) {
          const relative = filePath.substring(cleanOld.length);
          const newFilePath = `${cleanNew}${relative}`;
          next.delete(filePath);
          next.add(newFilePath);
        }
      });
      return next;
    });

    setOpenFiles((prev) =>
      prev.map((filePath) => {
        if (filePath.startsWith(`${cleanOld}/`)) {
          const relative = filePath.substring(cleanOld.length);
          return `${cleanNew}${relative}`;
        }
        return filePath;
      })
    );

    setActiveFile((prev) => {
      if (prev && prev.startsWith(`${cleanOld}/`)) {
        const relative = prev.substring(cleanOld.length);
        return `${cleanNew}${relative}`;
      }
      return prev;
    });

    setEmptyFolders((prev) =>
      prev.map((f) => {
        if (f === cleanOld) return cleanNew;
        if (f.startsWith(`${cleanOld}/`)) {
          const relative = f.substring(cleanOld.length);
          return `${cleanNew}${relative}`;
        }
        return f;
      })
    );

    return true;
  }, [files, emptyFolders]);

  return {
    files,
    emptyFolders,
    unsavedFiles,
    openFiles,
    activeFile,
    isSaving,
    loadFiles,
    setFileContent,
    openFile,
    closeFile,
    setActiveFile,
    createFolder,
    createFile,
    deleteFile,
    deleteFolder,
    saveToServer,
    renameFile,
    renameFolder
  };
}
