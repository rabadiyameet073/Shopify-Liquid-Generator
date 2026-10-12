import React, { useEffect, useState, useCallback, useMemo, useRef } from 'react';
import HeaderBar from '../components/HeaderBar/HeaderBar';
import AgentChat from '../components/AgentChat/AgentChat';
import CodeEditor from '../components/CodeEditor/CodeEditor';
import FileExplorer from '../components/CodeEditor/FileExplorer';
import PreviewPane from '../components/Preview/PreviewPane';

import useJobFiles from '../hooks/useJobFiles';
import useAgentState, { AgentStates } from '../hooks/useAgentState';
import useWebSocket from '../hooks/useWebSocket';
import * as api from '../lib/api';

import './ide.css';

/**
 * Ide Page — A VS Code-style 3-panel workspace compiling liquid models live.
 * 
 * Props:
 *   - jobId: string | null — current job id to load
 *   - onBackToLanding: () => void — return callback
 *   - showNotification: (msg: string, type: string) => void — toast triggers
 */
export default function Ide({ jobId, onBackToLanding, showNotification }) {
  const {
    files,
    emptyFolders,
    unsavedFiles,
    openFiles,
    activeFile,
    loadFiles,
    setFileContent,
    openFile,
    closeFile,
    setActiveFile,
    createFolder,
    createFile,
    deleteFile,
    deleteFolder,
    saveToServer,
    renameFile,
    renameFolder
  } = useJobFiles();

  const {
    currentState,
    setCurrentState,
    messages,
    addMessage,
    handleComponentImageUploaded,
    handleSectionImageUploaded,
    handlePromptSubmitted,
    handleGenerationComplete,
    clearChat
  } = useAgentState(jobId);

  const { messages: wsMessages, connectionStatus } = useWebSocket(jobId);

  const [jobLabel, setJobLabel] = useState('job-session');
  const [totalCost, setTotalCost] = useState(0.0);
  const [totalTokens, setTotalTokens] = useState(0);

  // Theme state: 'dark' (default black design) or 'cream' (warm cream design)
  const [theme, setTheme] = useState('dark');

  const toggleTheme = () => {
    setTheme((prev) => (prev === 'dark' ? 'cream' : 'dark'));
  };

  // States for panel widths
  const [sidebarWidth, setSidebarWidth] = useState(310);
  const [explorerWidth, setExplorerWidth] = useState(230);
  const [previewWidth, setPreviewWidth] = useState(450);
  const [showPreview, setShowPreview] = useState(true);

  // States for proposed edits review
  const [pendingChanges, setPendingChanges] = useState(null);
  const [isDiffView, setIsDiffView] = useState(false);

  // Refs to prevent duplicate WebSockets processing loops
  const hasProcessedComplete = useRef(false);
  const hasProcessedError = useRef(false);

  // Reset completion refs when jobId changes
  useEffect(() => {
    hasProcessedComplete.current = false;
    hasProcessedError.current = false;
  }, [jobId]);

  // Handle window resizing to keep editor width >= 200px
  useEffect(() => {
    const handleResize = () => {
      const totalWidth = window.innerWidth;
      const activePreviewWidth = showPreview ? previewWidth : 0;
      const neededSpace = sidebarWidth + explorerWidth + activePreviewWidth + 200;
      
      if (neededSpace > totalWidth) {
        let remaining = neededSpace - totalWidth;
        
        if (showPreview && previewWidth > 250) {
          const reducePreview = Math.min(previewWidth - 250, remaining);
          setPreviewWidth((w) => Math.max(250, w - reducePreview));
          remaining -= reducePreview;
        }
        
        if (remaining > 0 && explorerWidth > 120) {
          const reduceExplorer = Math.min(explorerWidth - 120, remaining);
          setExplorerWidth((w) => Math.max(120, w - reduceExplorer));
          remaining -= reduceExplorer;
        }
        
        if (remaining > 0 && sidebarWidth > 200) {
          const reduceSidebar = Math.min(sidebarWidth - 200, remaining);
          setSidebarWidth((w) => Math.max(200, w - reduceSidebar));
        }
      }
    };

    window.addEventListener('resize', handleResize);
    handleResize();

    return () => window.removeEventListener('resize', handleResize);
  }, [sidebarWidth, explorerWidth, previewWidth, showPreview]);

  const previewFiles = useMemo(() => {
    if (!pendingChanges) return files;
    return { ...files, ...pendingChanges };
  }, [files, pendingChanges]);

  const handleAcceptChanges = () => {
    if (!pendingChanges) return;
    Object.entries(pendingChanges).forEach(([filePath, content]) => {
      setFileContent(filePath, content);
    });
    setPendingChanges(null);
    setIsDiffView(false);
    showNotification('AI proposed edits successfully accepted.', 'success');
  };

  const handleRejectChanges = () => {
    setPendingChanges(null);
    setIsDiffView(false);
    showNotification('AI proposed edits discarded.', 'info');
  };

  const startResizing = (mouseDownEvent, panel) => {
    mouseDownEvent.preventDefault();
    const startX = mouseDownEvent.clientX;
    const startWidth = panel === 'sidebar' ? sidebarWidth 
                     : panel === 'explorer' ? explorerWidth 
                     : previewWidth;

    const doDrag = (mouseMoveEvent) => {
      const deltaX = mouseMoveEvent.clientX - startX;
      let newWidth = startWidth + (panel === 'preview' ? -deltaX : deltaX);
      const totalWidth = window.innerWidth;
      
      if (panel === 'sidebar') {
        const maxSidebar = totalWidth - explorerWidth - (showPreview ? previewWidth : 0) - 200;
        newWidth = Math.max(200, Math.min(Math.max(200, maxSidebar), newWidth));
        setSidebarWidth(newWidth);
      } else if (panel === 'explorer') {
        const maxExplorer = totalWidth - sidebarWidth - (showPreview ? previewWidth : 0) - 200;
        newWidth = Math.max(120, Math.min(Math.max(120, maxExplorer), newWidth));
        setExplorerWidth(newWidth);
      } else if (panel === 'preview') {
        const maxPreview = totalWidth - sidebarWidth - explorerWidth - 200;
        newWidth = Math.max(250, Math.min(Math.max(250, maxPreview), newWidth));
        setPreviewWidth(newWidth);
      }
    };

    const stopDrag = () => {
      document.removeEventListener('mousemove', doDrag);
      document.removeEventListener('mouseup', stopDrag);
    };

    document.addEventListener('mousemove', doDrag);
    document.addEventListener('mouseup', stopDrag);
  };

  // 1. Initial job load lifecycle
  useEffect(() => {
    if (!jobId) return;

    let pollInterval = null;

    const loadJobDetails = async () => {
      try {
        // Fetch job metadata
        const job = await api.getJob(jobId);
        setJobLabel(job.tags && job.tags.length > 0 ? job.tags.join('-') : 'liquid-section');
        setTotalCost(job.total_cost_usd || 0.0);
        setTotalTokens(job.total_tokens || 0);

        if (job.status === 'done') {
          // Job is already compiled, load existing files
          const filesData = await api.getJobFiles(jobId);
          loadFiles(filesData.files || {});
          handleGenerationComplete(Object.keys(filesData.files || {}).length);
        } else if (job.status === 'failed') {
          setCurrentState(AgentStates.IDLE);
          showNotification(
            job.error_message || job.description || 'AI generation failed. Check your API keys in .env and retry.',
            'error'
          );
          addMessage(
            'agent',
            `❌ ${job.error_message || job.description || 'Generation failed for this job.'}`
          );
        } else {
          // Set to generating state to wait for WS / polling
          setCurrentState(AgentStates.GENERATING);

          // Poll job status every 2 seconds as a fallback
          pollInterval = setInterval(async () => {
            try {
              const currentJob = await api.getJob(jobId);
              if (currentJob.status === 'done') {
                clearInterval(pollInterval);
                const filesData = await api.getJobFiles(jobId);
                loadFiles(filesData.files || {});
                handleGenerationComplete(Object.keys(filesData.files || {}).length);
                setTotalCost(currentJob.total_cost_usd || 0.0);
                setTotalTokens(currentJob.total_tokens || 0);
              } else if (currentJob.status === 'failed') {
                clearInterval(pollInterval);
                setCurrentState(AgentStates.IDLE);
                showNotification(
                  currentJob.error_message || currentJob.description || 'AI generation failed.',
                  'error'
                );
              }
            } catch (pollErr) {
              console.error("Error polling job status:", pollErr);
            }
          }, 2000);
        }

        // Fetch and display assistant chat history
        try {
          const chatData = await api.getChatHistory(jobId);
          if (chatData && chatData.history && chatData.history.length > 0) {
            clearChat();
            chatData.history.forEach((msg) => {
              addMessage(msg.role === 'user' ? 'user' : 'agent', msg.message);
            });
            setCurrentState(AgentStates.REVIEW_MODE);
          }
        } catch (chatErr) {
          console.error("Failed to load chat history", chatErr);
        }
      } catch (err) {
        console.error('Failed to initialize job workspace:', err);
        showNotification('Failed to load job files from server.', 'error');
      }
    };

    loadJobDetails();

    return () => {
      if (pollInterval) {
        clearInterval(pollInterval);
      }
    };
  }, [jobId, loadFiles, showNotification, handleGenerationComplete, setCurrentState, clearChat, addMessage]);

  // 2. WebSocket stream message processor
  useEffect(() => {
    if (wsMessages.length === 0) return;
    const latestMsg = wsMessages[wsMessages.length - 1];

    if (latestMsg.cost_so_far !== undefined) {
      setTotalCost(latestMsg.cost_so_far);
    }

    if (latestMsg.step === 'complete' && latestMsg.files) {
      if (!hasProcessedComplete.current) {
        hasProcessedComplete.current = true;
        loadFiles(latestMsg.files);
        setTotalCost(latestMsg.total_cost || 0);
        setTotalTokens(latestMsg.total_tokens || 0);
        handleGenerationComplete(Object.keys(latestMsg.files).length);
        showNotification('AI Generation completed successfully!', 'success');
      }
    } else if (latestMsg.step === 'error') {
      if (!hasProcessedError.current) {
        hasProcessedError.current = true;
        setCurrentState(AgentStates.IDLE);
        addMessage('agent', `❌ Generation failed: ${latestMsg.error || 'Unknown error'}`);
        showNotification('Pipeline execution failed.', 'error');
      }
    }
  }, [wsMessages, loadFiles, handleGenerationComplete, showNotification, setCurrentState, addMessage]);

  // 3. Document save logic (Ctrl+S / Save click)
  const handleSaveFile = useCallback(async (filename) => {
    if (!jobId) return;
    try {
      showNotification(`Saving edits...`, 'success');
      const response = await saveToServer(jobId);
      if (response && response.status === 'saved') {
        try {
          const costData = await api.getJobCost(jobId);
          if (costData?.total_cost_usd != null) {
            setTotalCost(costData.total_cost_usd);
            setTotalTokens(costData.total_tokens || 0);
          }
        } catch (_) {
          /* cost endpoint optional */
        }
        showNotification('Edits saved to model context successfully!', 'success');
        addMessage('agent', `💾 Saved edits to model! Improvement summary: ${response.improvement_summary || 'Updated CSS/Liquid values'}`);
      } else {
        showNotification('No changes detected since last save.', 'success');
      }
    } catch (err) {
      showNotification('Failed to save files.', 'error');
    }
  }, [jobId, saveToServer, showNotification, addMessage]);

  // 4. Chat messaging processor (IDE assistant — not full regeneration pipeline)
  const handleChatSendMessage = async (text) => {
    if (!jobId || currentState !== AgentStates.REVIEW_MODE) {
      return;
    }

    addMessage('user', text);
    setCurrentState(AgentStates.CHAT_LOADING);

    try {
      const response = await api.sendChatMessage(jobId, text, files, activeFile);
      if (response.files && Object.keys(response.files).length > 0) {
        setPendingChanges(response.files);
        setIsDiffView(true);
      }
      addMessage('agent', response.message);
    } catch (err) {
      console.error('Assistant chat error', err);
      addMessage('agent', `❌ Assistant error: ${err.message || err}`);
    } finally {
      setCurrentState(AgentStates.REVIEW_MODE);
    }
  };

  // 5. Image upload zones helper inside chat
  const handleChatImageUpload = (file, type) => {
    if (type === 'component') {
      handleComponentImageUploaded(file.name);
    } else {
      handleSectionImageUploaded(file.name);
    }
  };

  const handleChatSkipSectionImage = () => {
    handleSectionImageUploaded(null);
  };

  return (
    <div className={`ide-layout theme-${theme}`}>
      {/* Header bar showing connection status and totalcost */}
      <HeaderBar 
        jobLabel={jobLabel} 
        totalCost={totalCost} 
        connectionStatus={connectionStatus}
        onBackToLanding={onBackToLanding}
        onSave={() => handleSaveFile(activeFile)}
        theme={theme}
        onToggleTheme={toggleTheme}
        showPreview={showPreview}
        onTogglePreview={() => setShowPreview((p) => !p)}
      />

      {/* Main split dashboard pane */}
      <div className="ide-layout__body">
        {/* Left Side: Agent Chat */}
        <div className="ide-layout__sidebar" style={{ width: `${sidebarWidth}px` }}>
          <AgentChat 
            messages={messages}
            currentState={currentState}
            onSendMessage={handleChatSendMessage}
            onImageUpload={handleChatImageUpload}
            onSkipSectionImage={handleChatSkipSectionImage}
            progressSteps={wsMessages}
            currentCost={totalCost}
          />
        </div>

        {/* Resizer Handle 1 */}
        <div className="resizer-handle" onMouseDown={(e) => startResizing(e, 'sidebar')} />

        {/* Left-Center Side: File Explorer tree */}
        <div className="ide-layout__explorer" style={{ width: `${explorerWidth}px` }}>
          <FileExplorer 
            files={files}
            emptyFolders={emptyFolders}
            activeFile={activeFile}
            unsavedFiles={unsavedFiles}
            onFileSelect={openFile}
            onCreateFile={createFile}
            onCreateFolder={createFolder}
            onDeleteFile={deleteFile}
            onDeleteFolder={deleteFolder}
            onRenameFile={renameFile}
            onRenameFolder={renameFolder}
            showNotification={showNotification}
          />
        </div>

        {/* Resizer Handle 2 */}
        <div className="resizer-handle" onMouseDown={(e) => startResizing(e, 'explorer')} />

        {/* Center Side: Monaco Code Editor */}
        <div className="ide-layout__editor" style={{ flex: 1, minWidth: '200px' }}>
          <CodeEditor 
            files={files}
            openFiles={openFiles}
            activeFile={activeFile}
            unsavedFiles={unsavedFiles}
            pendingChanges={pendingChanges}
            isDiffView={isDiffView}
            onToggleDiff={() => setIsDiffView(!isDiffView)}
            onAcceptChanges={handleAcceptChanges}
            onRejectChanges={handleRejectChanges}
            onFileChange={setFileContent}
            onSave={handleSaveFile}
            onTabSelect={setActiveFile}
            onTabClose={closeFile}
            theme={theme}
          />
        </div>

        {/* Resizer Handle 3 */}
        {showPreview && (
          <div className="resizer-handle" onMouseDown={(e) => startResizing(e, 'preview')} />
        )}

        {/* Right Side: Liquid rendered Preview pane */}
        {showPreview && (
          <div className="ide-layout__preview" style={{ width: `${previewWidth}px` }}>
            <PreviewPane 
              files={previewFiles}
              onSaveToModel={() => handleSaveFile(activeFile)}
              totalCost={totalCost}
              totalTokens={totalTokens}
            />
          </div>
        )}
      </div>
    </div>
  );
}
