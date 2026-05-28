/**
 * ProgressBar Component — generation progress indicator in the chat.
 *
 * Props:
 *   - steps: { name: string, status: "pending" | "done" | "in_progress" }[]
 *   - currentStep: string
 *   - percentComplete: number (0-100)
 *   - costSoFar: number — live cost ticker
 *
 * Visual:
 *   - Filled/unfilled progress bar
 *   - Step names with status icons (✅ done, ⏳ in_progress, ○ pending)
 *   - Live cost ticker below the bar
 */

// TODO: Implement ProgressBar component
// TODO: Render progress bar with step indicators

export default function ProgressBar() {
  return (
    <div className="progress-bar">
      {/* TODO: Progress bar visual */}
      {/* TODO: Step status indicators */}
      {/* TODO: Live cost ticker */}
    </div>
  )
}
