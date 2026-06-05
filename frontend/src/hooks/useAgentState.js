import { useState, useEffect, useCallback } from 'react';

export const AgentStates = {
  IDLE: 'IDLE',
  WAITING_FOR_COMPONENT_IMAGE: 'WAITING_FOR_COMPONENT_IMAGE',
  WAITING_FOR_SECTION_IMAGE: 'WAITING_FOR_SECTION_IMAGE',
  WAITING_FOR_PROMPT: 'WAITING_FOR_PROMPT',
  GENERATING: 'GENERATING',
  REVIEW_MODE: 'REVIEW_MODE',
  REGENERATING: 'REGENERATING',
  CHAT_LOADING: 'CHAT_LOADING',
};

/**
 * useAgentState Hook — manages the AI agent's conversation state machine.
 */
export default function useAgentState(jobId) {
  const [currentState, setCurrentState] = useState(AgentStates.IDLE);
  const [messages, setMessages] = useState([]);

  // Helper to add a message
  const addMessage = useCallback((role, content) => {
    setMessages((prev) => [
      ...prev,
      {
        id: Math.random().toString(36).substr(2, 9),
        role,
        content,
        timestamp: new Date()
      }
    ]);
  }, []);

  // Welcome message when starting
  useEffect(() => {
    if (jobId) {
      return;
    }
    if (messages.length === 0) {
      addMessage(
        'agent',
        "👋 Welcome! I'm your Shopify Liquid assistant. Upload a screenshot of your design component to get started."
      );
      setCurrentState(AgentStates.WAITING_FOR_COMPONENT_IMAGE);
    }
  }, [messages.length, addMessage, jobId]);

  const handleComponentImageUploaded = useCallback((fileName) => {
    addMessage('user', `Uploaded component screenshot: ${fileName}`);
    addMessage(
      'agent',
      "Nice component image! Now, please upload a full-page/container screenshot to help me analyze responsiveness and placement. If you don't have one, you can click \"Skip Section Image\" below."
    );
    setCurrentState(AgentStates.WAITING_FOR_SECTION_IMAGE);
  }, [addMessage]);

  const handleSectionImageUploaded = useCallback((fileName) => {
    if (fileName) {
      addMessage('user', `Uploaded container screenshot: ${fileName}`);
    } else {
      addMessage('user', 'Skipped container screenshot step.');
    }
    addMessage(
      'agent',
      'Got the image setup. Please tell me your detailed instructions or custom text requirements for the section (e.g. "Create a clean, responsive hero banner with a dark background and a primary button").'
    );
    setCurrentState(AgentStates.WAITING_FOR_PROMPT);
  }, [addMessage]);

  const handlePromptSubmitted = useCallback((prompt) => {
    addMessage('user', prompt);
    addMessage(
      'agent',
      "I'm initiating the Shopify Liquid generation pipeline. Analyzing layouts, matching tags, and writing Liquid, CSS, and Schema setting files..."
    );
    setCurrentState(AgentStates.GENERATING);
  }, [addMessage]);

  const handleGenerationComplete = useCallback((filesCount = 5) => {
    addMessage(
      'agent',
      `✨ Generation complete! Created and packaged ${filesCount} files. They have been loaded into your code editor. Check the preview pane, make edits, or instruct me below to adjust things.`
    );
    setCurrentState(AgentStates.REVIEW_MODE);
  }, [addMessage]);

  const handleEditRequested = useCallback((prompt) => {
    addMessage('user', prompt);
    addMessage(
      'agent',
      `Updating code files based on: "${prompt}". Running regeneration pipeline...`
    );
    setCurrentState(AgentStates.REGENERATING);
  }, [addMessage]);

  const clearChat = useCallback(() => {
    setMessages([]);
    setCurrentState(AgentStates.IDLE);
  }, []);

  return {
    currentState,
    setCurrentState,
    messages,
    addMessage,
    handleComponentImageUploaded,
    handleSectionImageUploaded,
    handlePromptSubmitted,
    handleGenerationComplete,
    handleEditRequested,
    clearChat
  };
}
