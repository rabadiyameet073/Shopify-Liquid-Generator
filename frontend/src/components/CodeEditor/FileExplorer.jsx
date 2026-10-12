import React, { useState, useMemo } from 'react';

/**
 * FileExplorer Component — tree view of generated files and folders.
 * 
 * Props:
 *   - files: Record<string, string> — all files
 *   - emptyFolders: string[] — empty folder paths
 *   - activeFile: string | null — current open file path
 *   - unsavedFiles: Set<string> — files with unsaved edits
 *   - onFileSelect: (filename: string) => void — open a file tab
 *   - onCreateFile: (filename: string) => boolean — create a new file
 *   - onCreateFolder: (foldername: string) => boolean — create a new folder
 *   - onDeleteFile: (filename: string) => void — delete a file
 *   - onDeleteFolder: (foldername: string) => void — delete a folder
 */
export default function FileExplorer({
  files = {},
  emptyFolders = [],
  activeFile = null,
  unsavedFiles = new Set(),
  onFileSelect,
  onCreateFile,
  onCreateFolder,
  onDeleteFile,
  onDeleteFolder,
  onRenameFile,
  onRenameFolder,
  showNotification
}) {
  const [expanded, setExpanded] = useState({
    sections: true,
    assets: true,
    snippets: true,
    config: false,
    schema: false,
    meta: false
  });

  const [searchQuery, setSearchQuery] = useState('');
  const [showNewFileInput, setShowNewFileInput] = useState(false);
  const [showNewFolderInput, setShowNewFolderInput] = useState(false);
  const [newInputName, setNewInputName] = useState('');

  // Determine the currently active directory to place new items
  const activeDirectory = useMemo(() => {
    if (!activeFile) return '';
    const parts = activeFile.split('/');
    if (parts.length <= 1) return '';
    return parts.slice(0, parts.length - 1).join('/');
  }, [activeFile]);

  // Toggle folder open state
  const toggleFolder = (path) => {
    setExpanded((prev) => ({
      ...prev,
      [path]: !prev[path]
    }));
  };

  // Collapse all folders
  const collapseAll = () => {
    setExpanded({});
  };

  // Helper icons and styles
  const getFileIcon = (name) => {
    if (name.endsWith('.liquid')) return '◆';
    if (name.endsWith('.css')) return '◇';
    if (name.endsWith('.js')) return '◇';
    if (name.endsWith('.json')) return '◇';
    return '📄';
  };

  const getFileColorClass = (name) => {
    if (name.endsWith('.liquid')) return 'file-icon--liquid';
    if (name.endsWith('.css')) return 'file-icon--css';
    if (name.endsWith('.js')) return 'file-icon--js';
    if (name.endsWith('.json')) return 'file-icon--json';
    return '';
  };

  // Handle inline creation input submit
  const handleInputSubmit = (e) => {
    e.preventDefault();
    const name = newInputName.trim();
    if (!name) {
      cancelCreation();
      return;
    }

    // Combine with current active directory if applicable
    const fullPath = activeDirectory ? `${activeDirectory}/${name}` : name;

    let success = false;
    if (showNewFileInput) {
      success = onCreateFile(fullPath);
    } else if (showNewFolderInput) {
      success = onCreateFolder(fullPath);
    }

    if (success) {
      // Auto-expand directory where it was created
      if (activeDirectory) {
        setExpanded((prev) => ({ ...prev, [activeDirectory]: true }));
      }
      cancelCreation();
    } else {
      alert('Failed to create item. Name might already exist or path is invalid.');
    }
  };

  const cancelCreation = () => {
    setShowNewFileInput(false);
    setShowNewFolderInput(false);
    setNewInputName('');
  };

  const handleInputKeyDown = (e) => {
    if (e.key === 'Escape') {
      cancelCreation();
    }
  };

  // Handle copy relative path to clipboard
  const handleCopyPathClick = (e, path) => {
    e.stopPropagation();
    navigator.clipboard.writeText(path)
      .then(() => {
        if (showNotification) {
          showNotification(`Copied path to clipboard: ${path}`, 'success');
        }
      })
      .catch((err) => {
        console.error('Failed to copy path: ', err);
      });
  };

  // Handle renaming of files and folders
  const handleRenameClick = (e, node) => {
    e.stopPropagation();
    const newName = window.prompt(`Rename "${node.name}" to:`, node.name);
    if (!newName) return;
    const trimmed = newName.trim();
    if (!trimmed || trimmed === node.name) return;

    // Construct new path relative to parent path
    const parts = node.path.split('/');
    parts[parts.length - 1] = trimmed;
    const newPath = parts.join('/');

    let success = false;
    if (node.isFolder) {
      if (onRenameFolder) {
        success = onRenameFolder(node.path, newPath);
      }
    } else {
      if (onRenameFile) {
        success = onRenameFile(node.path, newPath);
      }
    }

    if (success) {
      if (showNotification) {
        showNotification(`Renamed successfully to "${trimmed}"`, 'success');
      }
    } else {
      alert(`Failed to rename. The name might already exist or the path is invalid.`);
    }
  };

  // Build hierarchal tree structures
  const treeRoot = useMemo(() => {
    const root = { name: 'root', isFolder: true, path: '', children: {} };

    // Include folders created explicitly as empty
    emptyFolders.forEach((folderPath) => {
      const parts = folderPath.split('/').filter(Boolean);
      let current = root;
      let pathAccum = '';
      parts.forEach((part) => {
        pathAccum = pathAccum ? `${pathAccum}/${part}` : part;
        if (!current.children[part]) {
          current.children[part] = { name: part, path: pathAccum, isFolder: true, children: {} };
        }
        current = current.children[part];
      });
    });

    // Parse all files from states
    Object.keys(files).forEach((filePath) => {
      // Apply search query filter if typing
      if (searchQuery && !filePath.toLowerCase().includes(searchQuery.toLowerCase())) {
        return;
      }

      const parts = filePath.split('/').filter(Boolean);
      let current = root;
      let pathAccum = '';
      
      for (let i = 0; i < parts.length; i++) {
        const part = parts[i];
        pathAccum = pathAccum ? `${pathAccum}/${part}` : part;
        const isLast = i === parts.length - 1;

        if (isLast) {
          current.children[part] = { name: part, path: pathAccum, isFolder: false };
        } else {
          if (!current.children[part]) {
            current.children[part] = { name: part, path: pathAccum, isFolder: true, children: {} };
          }
          current = current.children[part];
        }
      }
    });

    return root;
  }, [files, emptyFolders, searchQuery]);

  // Render inline inputs inside tree
  const renderInlineInput = (type, depth) => {
    return (
      <form 
        onSubmit={handleInputSubmit} 
        className="tree-item-input-form"
        style={{ paddingLeft: `${depth * 12 + 10}px` }}
      >
        <span className="tree-item-input-icon">
          {type === 'folder' ? '📂' : '📄'}
        </span>
        <input
          type="text"
          value={newInputName}
          onChange={(e) => setNewInputName(e.target.value)}
          onKeyDown={handleInputKeyDown}
          onBlur={handleInputSubmit}
          placeholder={type === 'folder' ? 'Folder name...' : 'File name...'}
          autoFocus
          className="tree-item-inline-input"
        />
      </form>
    );
  };

  // Render node recursively
  const renderNode = (node, depth = 0) => {
    if (!node) return null;
    const isRoot = node.name === 'root';

    // Sort: Folders first, files second
    const sortedKeys = Object.keys(node.children || {}).sort((a, b) => {
      const aNode = node.children[a];
      const bNode = node.children[b];
      if (aNode.isFolder && !bNode.isFolder) return -1;
      if (!aNode.isFolder && bNode.isFolder) return 1;
      return a.localeCompare(b);
    });

    return (
      <React.Fragment key={node.path || 'root'}>
        {!isRoot && (
          <div
            className={`tree-item ${node.isFolder ? 'tree-folder' : 'tree-file'} ${
              activeFile === node.path ? 'tree-file--active' : ''
            }`}
            style={{ paddingLeft: `${depth * 12 + 6}px` }}
            onClick={(e) => {
              e.stopPropagation();
              if (node.isFolder) {
                toggleFolder(node.path);
              } else {
                onFileSelect(node.path);
              }
            }}
          >
            {node.isFolder ? (
              <>
                <span className={`tree-folder__chevron ${expanded[node.path] ? 'tree-folder__chevron--open' : ''}`}>
                  <svg width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
                    <polyline points="9 18 15 12 9 6"></polyline>
                  </svg>
                </span>
                <span className="tree-folder__icon">📂</span>
                <span className="tree-folder__name">{node.name}</span>
                <div className="tree-item__actions">
                  <button
                    type="button"
                    className="tree-item-action-btn"
                    title={`Copy folder path`}
                    onClick={(e) => handleCopyPathClick(e, node.path)}
                  >
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                      <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
                      <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
                    </svg>
                  </button>
                  <button
                    type="button"
                    className="tree-item-action-btn"
                    title={`Rename folder "${node.name}"`}
                    onClick={(e) => handleRenameClick(e, node)}
                  >
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M12 20h9"></path>
                      <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path>
                    </svg>
                  </button>
                  <button
                    type="button"
                    className="tree-item-action-btn tree-item-action-btn--delete"
                    title={`Delete folder "${node.name}"`}
                    onClick={(e) => {
                      e.stopPropagation();
                      if (window.confirm(`Are you sure you want to delete folder "${node.name}" and all its contents?`)) {
                        onDeleteFolder(node.path);
                      }
                    }}
                  >
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                      <polyline points="3 6 5 6 21 6"></polyline>
                      <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                    </svg>
                  </button>
                </div>
              </>
            ) : (
              <>
                <span className={`tree-file__icon ${getFileColorClass(node.name)}`}>
                  {getFileIcon(node.name)}
                </span>
                <span className="tree-file__name">{node.name}</span>
                {unsavedFiles.has(node.path) && (
                  <span className="tree-file__unsaved" title="Unsaved changes">●</span>
                )}
                <div className="tree-item__actions">
                  <button
                    type="button"
                    className="tree-item-action-btn"
                    title={`Copy file path`}
                    onClick={(e) => handleCopyPathClick(e, node.path)}
                  >
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                      <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
                      <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
                    </svg>
                  </button>
                  <button
                    type="button"
                    className="tree-item-action-btn"
                    title={`Rename file "${node.name}"`}
                    onClick={(e) => handleRenameClick(e, node)}
                  >
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                      <path d="M12 20h9"></path>
                      <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path>
                    </svg>
                  </button>
                  <button
                    type="button"
                    className="tree-item-action-btn tree-item-action-btn--delete"
                    title={`Delete file "${node.name}"`}
                    onClick={(e) => {
                      e.stopPropagation();
                      if (window.confirm(`Are you sure you want to delete file "${node.name}"?`)) {
                        onDeleteFile(node.path);
                      }
                    }}
                  >
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                      <polyline points="3 6 5 6 21 6"></polyline>
                      <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                    </svg>
                  </button>
                </div>
              </>
            )}
          </div>
        )}

        {/* Render Folder children if expanded */}
        {(isRoot || (node.isFolder && expanded[node.path])) && (
          <div className="tree-folder__children">
            {/* Render inline create input directly under active directory */}
            {node.path === activeDirectory && showNewFolderInput && renderInlineInput('folder', depth + 1)}
            {node.path === activeDirectory && showNewFileInput && renderInlineInput('file', depth + 1)}

            {sortedKeys.map((key) => renderNode(node.children[key], isRoot ? depth : depth + 1))}
          </div>
        )}
      </React.Fragment>
    );
  };

  return (
    <div className="file-explorer" id="file-explorer">
      {/* Header Panel */}
      <div className="file-explorer__header">
        <span className="file-explorer__header-title">Explorer</span>
        <div className="file-explorer__header-actions">
          <button
            className="icon-btn"
            title="New File (in current folder)"
            onClick={() => {
              setShowNewFolderInput(false);
              setShowNewFileInput(true);
            }}
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
              <polyline points="14 2 14 8 20 8"></polyline>
              <line x1="12" y1="18" x2="12" y2="12"></line>
              <line x1="9" y1="15" x2="15" y2="15"></line>
            </svg>
          </button>
          <button
            className="icon-btn"
            title="New Folder"
            onClick={() => {
              setShowNewFileInput(false);
              setShowNewFolderInput(true);
            }}
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"></path>
              <line x1="12" y1="11" x2="12" y2="17"></line>
              <line x1="9" y1="14" x2="15" y2="14"></line>
            </svg>
          </button>
          <button className="icon-btn" title="Collapse All Folders" onClick={collapseAll}>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <polyline points="4 14 10 14 10 20"></polyline>
              <polyline points="20 10 14 10 14 4"></polyline>
              <line x1="14" y1="10" x2="21" y2="3"></line>
              <line x1="3" y1="21" x2="10" y2="14"></line>
            </svg>
          </button>
        </div>
      </div>

      {/* Search Input Filter */}
      <div className="file-explorer__search">
        <input
          type="text"
          placeholder="Filter files..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="file-explorer__search-input"
        />
      </div>

      {/* Dynamic tree output */}
      <div className="file-explorer__tree">
        {renderNode(treeRoot)}
      </div>

      {/* Bottom indicator for active folder context */}
      {activeDirectory && (
        <div className="file-explorer__active-dir-badge">
          Target folder: <strong>{activeDirectory}/</strong>
        </div>
      )}
    </div>
  );
}
