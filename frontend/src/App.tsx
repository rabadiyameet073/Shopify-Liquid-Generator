/**
 * App.tsx — Main IDE Layout (3-Panel Design)
 *
 * Layout:
 *   ┌──────────────────────────────────────────────────────────────────┐
 *   │  🛍️ Shopify Liquid Generator    [Job: ...]  [$0.24]             │
 *   │  ┌────────────────┬─────────────────────┬───────────────────┐   │
 *   │  │  LEFT PANEL    │  CENTER PANEL       │  RIGHT PANEL     │   │
 *   │  │  Agent Chat    │  File Explorer      │  Live Preview    │   │
 *   │  │  + Upload      │  + Code Editor      │  + Viewport      │   │
 *   │  │  + History     │  (Monaco)           │  + Save to Model │   │
 *   │  └────────────────┴─────────────────────┴───────────────────┘   │
 *   └──────────────────────────────────────────────────────────────────┘
 *
 * Uses react-resizable-panels for the 3-panel resizable layout.
 * Fills 100% viewport height.
 *
 * State managed by hooks:
 *   - useAgentState() — conversation state machine
 *   - useJobFiles() — file contents, unsaved tracking
 *   - useWebSocket() — live progress updates
 */

// TODO: Import ResizablePanel components from react-resizable-panels
// TODO: Import AgentChat, CodeEditor, FileExplorer, PreviewPane components
// TODO: Import hooks (useAgentState, useJobFiles, useWebSocket)
// TODO: Build 3-panel layout with header bar
// TODO: Wire up state management between panels

function App() {
  return (
    <div className="app">
      {/* TODO: Header bar with app title, job label, cost badge */}
      {/* TODO: 3-panel resizable layout */}
      {/*   Left: AgentChat */}
      {/*   Center: FileExplorer + CodeEditor */}
      {/*   Right: PreviewPane */}
    </div>
  )
}

export default App
