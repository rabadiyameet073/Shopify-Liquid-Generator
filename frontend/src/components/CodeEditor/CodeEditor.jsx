import React, { useRef, useEffect } from 'react';
import Editor, { DiffEditor } from '@monaco-editor/react';

/**
 * CodeEditor Component — Monaco Editor wrapper with file tab support.
 * 
 * Props:
 *   - files: Record<string, string> — all files contents
 *   - openFiles: string[] — open tab file paths
 *   - activeFile: string | null — current open file
 *   - unsavedFiles: Set<string> — files with local changes
 *   - pendingChanges: Record<string, string> — proposed edits from chat assistant
 *   - isDiffView: boolean — toggles side-by-side proposed changes diff view
 *   - onToggleDiff: () => void — toggles diff mode
 *   - onAcceptChanges: () => void — accepts proposed edits
 *   - onRejectChanges: () => void — discards proposed edits
 *   - onFileChange: (filename: string, newContent: string) => void — content update callback
 *   - onSave: (filename: string) => void — Ctrl+S save event handler
 *   - onTabSelect: (filename: string) => void — tab switch handler
 *   - onTabClose: (filename: string) => void — tab close handler
 */
export default function CodeEditor({
  files = {},
  openFiles = [],
  activeFile = null,
  unsavedFiles = new Set(),
  pendingChanges = {},
  isDiffView = false,
  onToggleDiff,
  onAcceptChanges,
  onRejectChanges,
  onFileChange,
  onSave,
  onTabSelect,
  onTabClose,
  theme = 'dark'
}) {
  const editorRef = useRef(null);

  // Map file extension to Monaco language ID
  const getLanguage = (path) => {
    if (!path) return 'html';
    if (path.endsWith('.liquid')) return 'html'; // Fallback Liquid highlighting to HTML
    if (path.endsWith('.css')) return 'css';
    if (path.endsWith('.js') || path.endsWith('.jsx')) return 'javascript';
    if (path.endsWith('.json')) return 'json';
    if (path.endsWith('.md')) return 'markdown';
    return 'plaintext';
  };

  // Helper icons and styles
  const getTabIcon = (name) => {
    if (name.endsWith('.liquid')) return '◆';
    if (name.endsWith('.css')) return '◇';
    if (name.endsWith('.js')) return '◇';
    if (name.endsWith('.json')) return '◇';
    return '📄';
  };

  const getTabColorClass = (name) => {
    if (name.endsWith('.liquid')) return 'file-icon--liquid';
    if (name.endsWith('.css')) return 'file-icon--css';
    if (name.endsWith('.js')) return 'file-icon--js';
    if (name.endsWith('.json')) return 'file-icon--json';
    return '';
  };

  // Setup Monaco save shortcut (Ctrl+S / Cmd+S)
  const handleEditorDidMount = (editor, monaco) => {
    editorRef.current = editor;
    
    // Bind Ctrl+S / Cmd+S
    editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.KeyS, () => {
      const currentFile = activeFile;
      if (currentFile && onSave) {
        onSave(currentFile);
      }
    });
  };

  // Handle document level keyboard events in case Monaco doesn't have focus
  useEffect(() => {
    const handleKeyDown = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        e.preventDefault();
        if (activeFile && onSave) {
          onSave(activeFile);
        }
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [activeFile, onSave]);

  if (openFiles.length === 0 || !activeFile) {
    return (
      <div className="editor-panel" id="code-editor" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div className="editor-panel__empty-state">
          <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1" strokeLinecap="round" strokeLinejoin="round">
            <path d="M6 2L3 6v14a2 2 0 002 2h14a2 2 0 002-2V6l-3-4z" />
            <line x1="3" y1="6" x2="21" y2="6" />
            <path d="M16 10a4 4 0 01-8 0" />
          </svg>
          <p>Select or create a file to open and edit code</p>
        </div>
      </div>
    );
  }

  const fileContent = files[activeFile] || '';
  const hasProposedChanges = pendingChanges && Object.keys(pendingChanges).length > 0;

  return (
    <div className="editor-panel" id="code-editor">
      {/* Tab Bar */}
      <div className="editor-panel__tabs">
        {openFiles.map((filename) => {
          const isTabActive = activeFile === filename;
          const isUnsaved = unsavedFiles.has(filename);
          const parts = filename.split('/');
          const displayName = parts[parts.length - 1];

          return (
            <div
              key={filename}
              className={`file-tab ${isTabActive ? 'file-tab--active' : ''}`}
              onClick={() => onTabSelect(filename)}
              title={filename}
            >
              <span className={`file-tab__icon ${getTabColorClass(filename)}`}>
                {getTabIcon(filename)}
              </span>
              <span className="file-tab__name">{displayName}</span>
              {isUnsaved && <span className="file-tab__unsaved" title="Unsaved changes">●</span>}
              <button
                type="button"
                className="file-tab__close"
                onClick={(e) => {
                  e.stopPropagation();
                  onTabClose(filename);
                }}
              >
                ✕
              </button>
            </div>
          );
        })}
      </div>

      {/* Proposed Changes Banner */}
      {hasProposedChanges && (
        <div className="pending-changes-banner">
          <span className="banner-title">Proposed edits from AI Assistant ({Object.keys(pendingChanges).length} file(s) changed)</span>
          <div className="banner-buttons">
            <button type="button" className="banner-btn banner-btn--view" onClick={onToggleDiff}>
              {isDiffView ? 'Hide Diff View' : 'View Changes (Diff)'}
            </button>
            <button type="button" className="banner-btn banner-btn--accept" onClick={onAcceptChanges}>
              Accept All
            </button>
            <button type="button" className="banner-btn banner-btn--reject" onClick={onRejectChanges}>
              Discard
            </button>
          </div>
        </div>
      )}

      {/* Editor Content Area */}
      <div className="editor-panel__content">
        {isDiffView && pendingChanges && pendingChanges[activeFile] !== undefined ? (
          <DiffEditor
            height="100%"
            theme={theme === 'dark' ? 'vs-dark' : 'light'}
            language={getLanguage(activeFile)}
            original={fileContent}
            modified={pendingChanges[activeFile]}
            options={{
              minimap: { enabled: false },
              fontSize: 13,
              fontFamily: "'JetBrains Mono', ui-monospace, monospace",
              scrollBeyondLastLine: false,
              wordWrap: 'on',
              lineNumbers: 'on',
              tabSize: 2,
              automaticLayout: true,
              readOnly: true,
              padding: { top: 8, bottom: 8 }
            }}
          />
        ) : (
          <Editor
            height="100%"
            theme={theme === 'dark' ? 'vs-dark' : 'light'}
            language={getLanguage(activeFile)}
            value={fileContent}
            onChange={(val) => onFileChange(activeFile, val || '')}
            onMount={handleEditorDidMount}
            options={{
              minimap: { enabled: false },
              fontSize: 13,
              fontFamily: "'JetBrains Mono', ui-monospace, monospace",
              scrollBeyondLastLine: false,
              wordWrap: 'on',
              lineNumbers: 'on',
              tabSize: 2,
              automaticLayout: true,
              padding: { top: 8, bottom: 8 }
            }}
          />
        )}
      </div>

      {/* Status Bar */}
      <div className="editor-panel__statusbar">
        <div className="editor-panel__statusbar-left">
          <span className="editor-panel__statusbar-item">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
              <polyline points="14 2 14 8 20 8"></polyline>
            </svg>
            {activeFile.split('.').pop()?.toUpperCase()}
          </span>
          <span className="editor-panel__statusbar-item">
            Spaces: 2
          </span>
        </div>
        <div className="editor-panel__statusbar-right">
          <span className="editor-panel__statusbar-item">UTF-8</span>
          <span className="editor-panel__statusbar-item">LF</span>
        </div>
      </div>
    </div>
  );
}
