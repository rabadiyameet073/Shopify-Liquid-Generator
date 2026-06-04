/**
 * useJobFiles Hook — manages generated file contents for the editor.
 *
 * Exposes:
 *   - files: Record<string, string> — all file contents (filename → content)
 *   - setFileContent(filename: string, content: string) — update a file on edit
 *   - unsavedFiles: Set<string> — filenames with unsaved local changes
 *   - loadFiles(files: Record<string, string>) — populate from WebSocket "complete" or API
 *   - saveToModel(jobId: string) — calls API with all current file contents
 *   - activeFile: string | null — currently selected file
 *   - setActiveFile(filename: string) — switch active file
 *   - openFiles: string[] — list of open tab filenames
 *
 * Notes:
 *   - Files loaded from WebSocket "complete" message or GET /jobs/{id}/files
 *   - unsavedFiles tracks which files have been edited since last save
 *   - saveToModel() calls POST /jobs/{id}/save-to-model with all files
 */

// TODO: Import useState from React
// TODO: Implement useJobFiles() hook
// TODO: Track file contents, unsaved state, open tabs, active file
