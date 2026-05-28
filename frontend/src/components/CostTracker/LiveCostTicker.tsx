/**
 * LiveCostTicker Component — real-time cost counter during generation.
 *
 * Props:
 *   - costSoFar: number — updates on each WebSocket cost message
 *   - isActive: boolean — whether generation is running
 *
 * Visual:
 *   - Animated counter that updates as each pipeline step completes
 *   - Shows "$0.012... $0.024..." format
 *   - Shown inside the agent chat during GENERATING state
 */

// TODO: Implement LiveCostTicker component
// TODO: Animate cost value changes

export default function LiveCostTicker() {
  return (
    <span className="live-cost-ticker">
      {/* TODO: Animated cost display */}
    </span>
  )
}
