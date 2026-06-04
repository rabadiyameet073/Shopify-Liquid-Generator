/**
 * useAgentState Hook — manages the AI agent's conversation state machine.
 *
 * States (in order):
 *   IDLE → WAITING_FOR_COMPONENT_IMAGE → WAITING_FOR_SECTION_IMAGE
 *   → WAITING_FOR_PROMPT → GENERATING → REVIEW_MODE → REGENERATING → REVIEW_MODE
 *
 * Exposes:
 *   - currentState: AgentState
 *   - messages: array of chat messages (agent + user)
 *   - handleComponentImageUploaded(file: File)
 *   - handleSectionImageUploaded(file: File | null)  (null = skip)
 *   - handlePromptSubmitted(prompt: string)
 *   - handleGenerationComplete(files: Record<string, string>)
 *   - handleEditRequested(prompt: string)
 *
 * Each state transition adds the appropriate agent message to the conversation.
 */

// TODO: Import useState from React
// TODO: Define AgentState enum
// TODO: Define Message type { role: "agent" | "user", content: string, timestamp: Date }
// TODO: Implement useAgentState() hook with state transitions
// TODO: Add welcome message on initial state
