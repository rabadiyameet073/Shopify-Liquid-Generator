/**
 * CostDashboard Component — expandable cost breakdown panel in the right panel.
 *
 * Props:
 *   - jobId: string | null
 *   - totalCost: number
 *   - totalTokens: number
 *   - steps: CostLog[] — per-step breakdown
 *
 * Features:
 *   - Job total cost and token count
 *   - Expandable per-step breakdown table (step, model, tokens, cost)
 *   - All-time total fetched from GET /cost/summary
 */

// TODO: Implement CostDashboard component
// TODO: Fetch per-job cost from API
// TODO: Render expandable breakdown table

export default function CostDashboard() {
  return (
    <div className="cost-dashboard">
      {/* TODO: Job total cost display */}
      {/* TODO: Expandable step breakdown table */}
      {/* TODO: All-time total section */}
    </div>
  )
}
