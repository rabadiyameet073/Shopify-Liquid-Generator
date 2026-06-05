import React, { useRef, useEffect, useState } from 'react';
import { AgentStates } from '../../hooks/useAgentState';

/**
 * AgentChat Component — left panel chat interface.
 * 
 * Props:
 *   - messages: Array<{ id, role, content, timestamp }> — history
 *   - currentState: AgentState — current state
 *   - onSendMessage: (text: string) => void — callback for sending message
 *   - onImageUpload: (file: File, type: "component" | "section") => void — file upload callback
 *   - onSkipSectionImage: () => void — callback to skip section image
 *   - progressSteps: Array<object> — WS progress messages
 *   - currentCost: number — live session cost
 */
export default function AgentChat({
  messages = [],
  currentState = AgentStates.IDLE,
  onSendMessage,
  onImageUpload,
  onSkipSectionImage,
  progressSteps = [],
  currentCost = 0
}) {
  const [inputText, setInputText] = useState('');
  const chatEndRef = useRef(null);
  const componentInputRef = useRef(null);
  const sectionInputRef = useRef(null);

  // Auto-scroll to bottom of chat
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, currentState, progressSteps]);

  const handleSubmit = (e) => {
    e.preventDefault();
    const text = inputText.trim();
    if (!text) return;
    onSendMessage(text);
    setInputText('');
  };

  const handleFileChange = (e, type) => {
    const file = e.target.files?.[0];
    if (file && onImageUpload) {
      onImageUpload(file, type);
    }
  };

  const isInputDisabled = 
    currentState === AgentStates.GENERATING || 
    currentState === AgentStates.REGENERATING ||
    currentState === AgentStates.CHAT_LOADING ||
    currentState === AgentStates.WAITING_FOR_COMPONENT_IMAGE ||
    currentState === AgentStates.WAITING_FOR_SECTION_IMAGE;

  // Format message timestamps
  const formatTime = (date) => {
    if (!date) return '';
    const d = new Date(date);
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  // Helper to map WebSocket events to user-friendly titles
  const getProgressLabel = (msg) => {
    if (msg.step === 'init') return 'Initializing job workspace';
    if (msg.step === 'image_desc') return 'Analyzing design layout and colors (Gemini Vision)';
    if (msg.step === 'tags') return 'Generating semantic tags for RAG matching';
    if (msg.step === 'vector_fetch') return 'Searching improvement vectors (PGVector RAG)';
    if (msg.step === 'code_gen') return 'Generating Shopify Liquid, CSS, and Schema (Gemini)';
    if (msg.step === 'packaging') return 'Packaging files and writing ZIP archive';
    if (msg.step === 'complete') return 'Finalizing job';
    return msg.step || 'Running pipeline';
  };

  return (
    <div className="chat-panel" id="chat-panel">
      {/* Panel Header */}
      <div className="chat-panel__header">
        <span className="chat-panel__header-title">Assistant Chat</span>
        <span className="chat-panel__header-badge">
          Status: {currentState.replace(/_/g, ' ')}
        </span>
      </div>

      {/* Messages Scroll Area */}
      <div className="chat-panel__messages">
        {messages.map((msg) => {
          const isAgent = msg.role === 'agent';
          return (
            <div
              key={msg.id}
              className={`chat-message ${!isAgent ? 'chat-message--user' : ''}`}
            >
              <div className={`chat-message__avatar ${isAgent ? 'chat-message__avatar--agent' : 'chat-message__avatar--user'}`}>
                {isAgent ? '🤖' : 'U'}
              </div>
              <div className="chat-message__body">
                <div className="chat-message__name">
                  {isAgent ? 'Shopify AI Assistant' : 'You'}
                </div>
                <div className="chat-message__content">
                  {msg.content}
                </div>
                <div className="chat-message__time">
                  {formatTime(msg.timestamp)}
                </div>
              </div>
            </div>
          );
        })}

        {/* Dynamic Image Upload Zone: Component Image */}
        {currentState === AgentStates.WAITING_FOR_COMPONENT_IMAGE && (
          <div className="chat-upload-zone">
            <p>Please upload a screenshot of your component layout reference.</p>
            <button
              type="button"
              className="chat-upload-btn"
              onClick={() => componentInputRef.current?.click()}
            >
              Select Component Screenshot
            </button>
            <input
              ref={componentInputRef}
              type="file"
              accept="image/*"
              onChange={(e) => handleFileChange(e, 'component')}
              style={{ display: 'none' }}
            />
          </div>
        )}

        {/* Dynamic Image Upload Zone: Section Image */}
        {currentState === AgentStates.WAITING_FOR_SECTION_IMAGE && (
          <div className="chat-upload-zone">
            <p>Optionally upload a full page screenshot showing container bounds.</p>
            <div className="chat-upload-actions">
              <button
                type="button"
                className="chat-upload-btn"
                onClick={() => sectionInputRef.current?.click()}
              >
                Upload Page Screenshot
              </button>
              <button
                type="button"
                className="chat-skip-btn"
                onClick={onSkipSectionImage}
              >
                Skip Step
              </button>
            </div>
            <input
              ref={sectionInputRef}
              type="file"
              accept="image/*"
              onChange={(e) => handleFileChange(e, 'section')}
              style={{ display: 'none' }}
            />
          </div>
        )}

        {currentState === AgentStates.CHAT_LOADING && (
          <div className="chat-pipeline-progress">
            <div className="chat-pipeline-progress__header">
              <span className="spinner-indicator" />
              <strong>Assistant is updating your files...</strong>
            </div>
          </div>
        )}

        {/* Pipeline Generation Stream Progress Display */}
        {(currentState === AgentStates.GENERATING || currentState === AgentStates.REGENERATING) && (
          <div className="chat-pipeline-progress">
            <div className="chat-pipeline-progress__header">
              <span className="spinner-indicator" />
              <strong>Running AI Pipeline...</strong>
              <span className="live-cost-badge">${currentCost.toFixed(4)}</span>
            </div>
            
            <div className="chat-pipeline-steps">
              {progressSteps.map((stepMsg, idx) => (
                <div key={idx} className="progress-step-row">
                  <span className={`step-dot ${stepMsg.status === 'done' ? 'step-dot--done' : 'step-dot--active'}`}>
                    {stepMsg.status === 'done' ? '✓' : '▶'}
                  </span>
                  <span className="step-label">
                    {getProgressLabel(stepMsg)}
                  </span>
                </div>
              ))}
              {progressSteps.length === 0 && (
                <p className="pulse-text">Connecting to WebSocket progress streams...</p>
              )}
            </div>
          </div>
        )}

        <div ref={chatEndRef} />
      </div>

      {/* Input Form at bottom */}
      <form onSubmit={handleSubmit} className="chat-panel__input-area">
        <div className="chat-panel__input-container">
          <textarea
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                handleSubmit(e);
              }
            }}
            placeholder={
              isInputDisabled
                ? 'Select files or wait for execution...'
                : 'Describe adjustments or ask assistant...'
            }
            disabled={isInputDisabled}
            rows={1}
          />
          <button
            type="submit"
            className="chat-panel__send-btn"
            disabled={isInputDisabled || !inputText.trim()}
            title="Send request"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <line x1="22" y1="2" x2="11" y2="13"></line>
              <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
            </svg>
          </button>
        </div>
      </form>
    </div>
  );
}
