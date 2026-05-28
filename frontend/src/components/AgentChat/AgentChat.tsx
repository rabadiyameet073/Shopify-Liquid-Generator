/**
 * AgentChat Component — left panel chat interface.
 *
 * Contains:
 *   - Conversation thread (MessageBubble list)
 *   - Image upload zones (when agent requests them)
 *   - Generation progress bar (during pipeline)
 *   - Text input bar at bottom
 *   - Agent state indicator
 *   - Live cost ticker
 *
 * Props:
 *   - messages: Message[] — conversation history
 *   - agentState: AgentState — current state
 *   - onSendMessage(text: string): void
 *   - onImageUpload(file: File, type: "component" | "section"): void
 *   - onSkipSectionImage(): void
 *   - progressSteps: WSMessage[] — generation progress
 *   - currentCost: number — live cost ticker value
 *
 * Notes:
 *   - Auto-scrolls to bottom on new messages
 *   - Input disabled during GENERATING state
 *   - Image upload zones appear contextually based on agent state
 */

// TODO: Import React and child components
// TODO: Implement AgentChat component
// TODO: Render message list, input bar, upload zones based on state

export default function AgentChat() {
  return (
    <div className="agent-chat">
      {/* TODO: Job history sidebar (collapsible) */}
      {/* TODO: Conversation thread */}
      {/* TODO: Image upload zone (contextual) */}
      {/* TODO: Progress bar (during generation) */}
      {/* TODO: Text input bar */}
    </div>
  )
}
