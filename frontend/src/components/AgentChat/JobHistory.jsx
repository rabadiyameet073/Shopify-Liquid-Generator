/**
 * JobHistory Component — collapsible sidebar listing past jobs.
 *
 * Props:
 *   - jobs: Job[] — list of past jobs
 *   - activeJobId: string | null — currently selected job
 *   - onJobSelect(jobId: string): void — callback when a job is clicked
 *
 * Features:
 *   - Collapsible panel (toggle open/closed with button)
 *   - Each job shows: label/tags, status indicator, cost badge ($X.XX)
 *   - Clicking a job reloads its files into editor + preview
 *   - Fetches job list from GET /jobs on page load
 */

// TODO: Implement JobHistory component
// TODO: Fetch jobs from API on mount
// TODO: Render collapsible sidebar with job entries

export default function JobHistory() {
  return (
    <div className="job-history">
      {/* TODO: Toggle button */}
      {/* TODO: Job list with cost badges */}
    </div>
  )
}
