/**
 * FileExplorer Component — tree view of generated files.
 *
 * Props:
 *   - files: Record<string, string> — all files (keys are paths like "sections/hero.liquid")
 *   - activeFile: string | null — currently selected file
 *   - onFileClick(filename: string): void
 *
 * Features:
 *   - Groups files by directory (sections/, assets/, schema/, meta/)
 *   - Each directory is a collapsible section
 *   - Highlights the currently active file
 *   - File icons based on extension
 */

// TODO: Implement FileExplorer component
// TODO: Parse filenames to extract directory structure
// TODO: Render collapsible directory tree

export default function FileExplorer() {
  return (
    <div className="file-explorer">
      {/* TODO: Directory tree with collapsible folders */}
      {/* TODO: File items with icons */}
    </div>
  )
}
