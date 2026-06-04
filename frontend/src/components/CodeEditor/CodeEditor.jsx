/**
 * CodeEditor Component — Monaco Editor wrapper with file tab support.
 *
 * Props:
 *   - files: Record<string, string> — all file contents
 *   - activeFile: string — currently open file
 *   - unsavedFiles: Set<string> — files with local changes
 *   - onFileChange(filename: string, newContent: string): void
 *   - onSave(filename: string): void — triggered on Ctrl+S / Cmd+S
 *   - onTabClick(filename: string): void
 *   - onTabClose(filename: string): void
 *
 * Features:
 *   - Uses @monaco-editor/react
 *   - Syntax highlighting for .liquid (html), .css, .js, .json
 *   - Multi-tab support with unsaved indicator (●)
 *   - Ctrl+S / Cmd+S triggers save callback + preview refresh
 *   - Auto language detection from file extension
 */

// TODO: Import Editor from @monaco-editor/react
// TODO: Implement CodeEditor component with tab bar + Monaco editor
// TODO: Map file extensions to Monaco language IDs

export default function CodeEditor() {
  return (
    <div className="code-editor">
      {/* TODO: File tabs bar (FileTab components) */}
      {/* TODO: Monaco Editor instance */}
    </div>
  )
}
