import { useEffect, useMemo, useRef, useState } from 'react'
import LoadingAnimation from '../components/LoadingAnimation'
import * as api from '../lib/api'

const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
const WS_BASE = import.meta.env.VITE_WS_BASE_URL || 'ws://localhost:8000'

export default function LandingPage({ onGenerationComplete, showNotification }) {
  const inputRef = useRef(null)
  const promptFileInputRef = useRef(null)
  const [selectedFiles, setSelectedFiles] = useState([])
  const [prompt, setPrompt] = useState('')
  const [showPromptBox, setShowPromptBox] = useState(false)
  const [uploadedFileName, setUploadedFileName] = useState('')
  const [isDragging, setIsDragging] = useState(false)
  const [isGenerating, setIsGenerating] = useState(false)
  const [apiDone, setApiDone] = useState(false)
  const [animationDone, setAnimationDone] = useState(false)
  const [previousItems, setPreviousItems] = useState([])
  const [newJobId, setNewJobId] = useState(null)
  const [currentWsStep, setCurrentWsStep] = useState('init')
  const [showAllHistory, setShowAllHistory] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')

  const filteredItems = useMemo(() => {
    if (!searchQuery) return previousItems;
    const q = searchQuery.toLowerCase();
    return previousItems.filter(item => 
      (item.name && item.name.toLowerCase().includes(q)) ||
      (item.status && item.status.toLowerCase().includes(q)) ||
      (item.id && item.id.toLowerCase().includes(q))
    );
  }, [previousItems, searchQuery]);

  const refreshJobs = async () => {
    try {
      const data = await api.getJobs()
      if (data) {
        const formatted = (data.jobs || []).map((job) => {
          const tagsList = job.tags || []
          let displayName = 'Shopify Section'
          if (tagsList.length > 0) {
            displayName = tagsList.join(', ')
          } else if (job.description) {
            displayName = job.description
          } else if (job.status === 'processing' || job.status === 'pending') {
            displayName = 'Generating Section...'
          }
          return {
            id: job.job_id,
            name: displayName,
            cost: job.total_cost_usd || 0,
            status: job.status,
            hasUserEdits: job.has_user_edits || false,
            updatedAt: new Date(job.created_at).toLocaleString(),
          }
        })
        setPreviousItems(formatted)
      }
    } catch (err) {
      console.error('Failed to load jobs history', err)
    }
  }

  useEffect(() => {
    refreshJobs()
  }, [])

  const openJobInIde = async (jobId) => {
    if (!jobId || !onGenerationComplete) return

    try {
      const job = await api.getJob(jobId)
      if (job.status === 'processing' || job.status === 'pending') {
        if (showNotification) {
          showNotification('This job is still generating. Wait for it to finish.', 'info')
        }
        return
      }
      if (job.status === 'failed') {
        if (showNotification) {
          showNotification(
            job.error_message || job.description || 'Generation failed. Check your API keys in .env and retry.',
            'error'
          )
        }
        return
      }

      const filesData = await api.getJobFiles(jobId)
      const fileCount = Object.keys(filesData.files || {}).length
      if (fileCount === 0) {
        if (showNotification) {
          showNotification('No generated files found for this job yet.', 'error')
        }
        return
      }

      onGenerationComplete(jobId)
    } catch (err) {
      console.error('openJobInIde', err)
      if (showNotification) {
        showNotification(err.message || 'Could not open job workspace.', 'error')
      }
    }
  }

  const handleUploadZip = async (jobId, event) => {
    const file = event.target.files?.[0]
    if (!file) return

    if (!file.name.endsWith('.zip')) {
      if (showNotification) {
        showNotification('Only ZIP archives are allowed.', 'error')
      }
      return
    }

    try {
      if (showNotification) {
        showNotification('Uploading edited ZIP archive...', 'success')
      }
      await api.uploadZip(jobId, file)
      await refreshJobs()
      if (showNotification) {
        showNotification('ZIP uploaded and vector models updated! Opening workspace...', 'success')
      }

      await openJobInIde(jobId)
    } catch (err) {
      console.error(err)
      if (showNotification) {
        showNotification(`Failed to upload ZIP: ${err.message || err}`, 'error')
      }
    }
  }

  const handleDeleteJob = async (jobId) => {
    if (!window.confirm("Are you sure you want to delete this job and all its files?")) {
      return
    }

    try {
      if (showNotification) {
        showNotification('Deleting job...', 'success')
      }
      await api.deleteJob(jobId)
      if (showNotification) {
        showNotification('Job deleted successfully.', 'success')
      }

      setPreviousItems((prev) => prev.filter((item) => item.id !== jobId))
    } catch (err) {
      console.error(err)
      if (showNotification) {
        showNotification(`Failed to delete job: ${err.message || err}`, 'error')
      }
    }
  }


  const handlePromptFileUpload = (event) => {
    const file = event.target.files?.[0]
    if (!file) return

    const extension = file.name.split('.').pop()?.toLowerCase()
    if (extension !== 'txt' && extension !== 'md') {
      if (showNotification) {
        showNotification('Only .txt and .md files are allowed to be uploaded.', 'error')
      }
      event.target.value = ''
      return
    }

    const reader = new FileReader()
    reader.onload = (e) => {
      const text = e.target?.result
      setPrompt(text)
      setShowPromptBox(true)
      setUploadedFileName(file.name)
      if (showNotification) {
        showNotification(`Successfully loaded prompt from ${file.name}`, 'success')
      }
    }
    reader.onerror = () => {
      if (showNotification) {
        showNotification('Failed to read the prompt file.', 'error')
      }
    }
    reader.readAsText(file)
    event.target.value = ''
  }

  const selectedPreviews = useMemo(
    () => selectedFiles.map((file) => ({ file, previewUrl: URL.createObjectURL(file) })),
    [selectedFiles],
  )

  useEffect(() => {
    return () => {
      selectedPreviews.forEach((preview) => URL.revokeObjectURL(preview.previewUrl))
    }
  }, [selectedPreviews])

  useEffect(() => {
    const handlePaste = (event) => {
      const items = event.clipboardData?.items
      if (!items) return

      const pastedFiles = []
      for (let i = 0; i < items.length; i++) {
        const item = items[i]
        if (item.type.startsWith('image/')) {
          const file = item.getAsFile()
          if (file) {
            // Use timestamp to give unique name to pasted screenshot
            const extension = file.type.split('/')[1] || 'png'
            const uniqueName = `pasted-image-${Date.now()}-${i + 1}.${extension}`
            const renamedFile = new File([file], uniqueName, { type: file.type })
            pastedFiles.push(renamedFile)
          }
        }
      }

      if (pastedFiles.length > 0) {
        setSelectedFiles((currentFiles) => [...currentFiles, ...pastedFiles])
      }
    }

    window.addEventListener('paste', handlePaste)
    return () => {
      window.removeEventListener('paste', handlePaste)
    }
  }, [])

  // Poll job status if WebSocket misses the complete event
  useEffect(() => {
    if (!isGenerating || !newJobId || apiDone) return

    const pollId = setInterval(async () => {
      try {
        const job = await api.getJob(newJobId)
        if (job.status === 'done') {
          setCurrentWsStep('complete')
          setApiDone(true)
        } else if (job.status === 'failed') {
          setCurrentWsStep('error')
          setIsGenerating(false)
          setApiDone(false)
          setAnimationDone(false)
          if (showNotification) {
            showNotification(
              job.error_message || job.description || 'Generation failed. Check your API keys in .env and retry.',
              'error'
            )
          }
        }
      } catch (err) {
        console.error('Job status poll failed', err)
      }
    }, 2500)

    return () => clearInterval(pollId)
  }, [isGenerating, newJobId, apiDone, showNotification])

  // Open IDE only after generation succeeded and files exist on disk
  useEffect(() => {
    if (!apiDone || !animationDone || !newJobId) return

    const openWhenReady = async () => {
      setIsGenerating(false)
      setApiDone(false)
      setAnimationDone(false)
      await openJobInIde(newJobId)
    }
    openWhenReady()
  }, [apiDone, animationDone, newJobId])

  const selectedLabel = useMemo(() => {
    if (selectedFiles.length === 0) return 'No image selected yet'
    if (selectedFiles.length === 1) return selectedFiles[0].name
    return `${selectedFiles.length} files selected`
  }, [selectedFiles])

  const handleFiles = (files) => {
    if (!files || files.length === 0) return
    const nextFiles = Array.from(files)
      .filter((file) => file.type.startsWith('image/'))
      .slice(0, 2)
    setSelectedFiles(nextFiles)
  }

  const handleDrop = (event) => {
    event.preventDefault()
    setIsDragging(false)
    handleFiles(event.dataTransfer.files)
  }

  const handleGenerate = async () => {
    if (selectedFiles.length === 0) return
    setIsGenerating(true)
    setApiDone(false)
    setAnimationDone(false)
    setCurrentWsStep('init')

    const formData = new FormData()
    selectedFiles.forEach((file) => {
      formData.append('images', file)
    })

    const finalPrompt = prompt.trim() || 'Create a clean, fully responsive, and highly customizable Shopify section based on this image. Include all necessary schema settings, presets, blocks, styles, and liquid logic in a single section file.'
    formData.append('user_prompt', finalPrompt)

    try {
      const data = await api.generateJob(formData)
      console.log("Job generated:", data)
      setNewJobId(data.job_id)

      if (showNotification) {
        showNotification(`Job Created! ID: ${data.job_id}. Starting generation...`, 'success')
      }

      const jobId = data.job_id
      let pollTimer = null
      let ws = null

      const finishSuccess = () => {
        if (pollTimer) clearInterval(pollTimer)
        if (ws && ws.readyState === WebSocket.OPEN) ws.close()
        setCurrentWsStep('complete')
        setApiDone(true)
        refreshJobs()
        if (showNotification) {
          showNotification('Shopify Liquid section generated successfully!', 'success')
        }
      }

      const finishFailure = (message) => {
        if (pollTimer) clearInterval(pollTimer)
        if (ws && ws.readyState === WebSocket.OPEN) ws.close()
        setIsGenerating(false)
        setApiDone(false)
        setAnimationDone(false)
        if (showNotification) {
          showNotification(message || 'Generation failed.', 'error')
        }
      }

      pollTimer = setInterval(async () => {
        try {
          const job = await api.getJob(jobId)
          if (job.status === 'done') {
            finishSuccess()
          } else if (job.status === 'failed') {
            finishFailure(
              job.error_message || job.description || 'Generation failed.'
            )
          }
        } catch (pollErr) {
          console.error('Job status poll error', pollErr)
        }
      }, 2500)

      const wsUrl = `${WS_BASE}/ws/jobs/${jobId}/progress`
      ws = new WebSocket(wsUrl)

      ws.onmessage = (event) => {
        try {
          const msg = JSON.parse(event.data)
          if (msg.step && msg.step !== 'replay') {
            setCurrentWsStep(msg.step)
          }
          if (msg.step === 'complete') {
            finishSuccess()
          } else if (msg.step === 'error') {
            finishFailure(`Generation failed: ${msg.error || 'Unknown error'}`)
          }
        } catch (err) {
          console.error('Error parsing websocket message in landing page', err)
        }
      }

      ws.onerror = (err) => {
        console.error('Websocket error in landing page (polling continues)', err)
      }

    } catch (error) {
      console.error("Error generating job", error)
      if (showNotification) {
        showNotification("Failed to generate job.", 'error')
      }
      setIsGenerating(false)
      setApiDone(false)
      setAnimationDone(false)
    }
  }

  const handleClearFiles = () => {
    setSelectedFiles([])
    if (inputRef.current) inputRef.current.value = ''
  }

  const handleRemoveFile = (indexToRemove) => {
    setSelectedFiles((currentFiles) => currentFiles.filter((_, index) => index !== indexToRemove))
  }

  return (
    <div className="app-shell">
      {isGenerating && (
        <LoadingAnimation 
          currentWsStep={currentWsStep} 
          onComplete={() => setAnimationDone(true)} 
        />
      )}
      <div className="infinite-slider-section" aria-label="Feature Highlight Ticker">
        <div className="infinite-slider-block">
          {/* Group 1 */}
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Screenshots to Liquid Sections</span>
          </div>
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Clean Liquid Code</span>
          </div>
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Code with Admin Settings</span>
          </div>
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Custom Section Schemas & Presets</span>
          </div>
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Online Store 2.0 Compliant</span>
          </div>
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Dynamic Blocks & Configs</span>
          </div>

          {/* Group 2 (duplicate for seamless loop) */}
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Screenshots to Liquid Sections</span>
          </div>
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Clean Liquid Code</span>
          </div>
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Code with Admin Settings</span>
          </div>
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Custom Section Schemas & Presets</span>
          </div>
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Online Store 2.0 Compliant</span>
          </div>
          <div className="banner-item">
            <span className="banner-icon">✦</span>
            <span>Dynamic Blocks & Configs</span>
          </div>
        </div>
      </div>

      <header className="site-header">
        <div className="brand">
          <div className="brand-mark">§</div>
          <span>Section&nbsp;/&nbsp;Code</span>
        </div>

      </header>

      <main className="upload-page">
        {showAllHistory ? (
          <section className="hero-card rise" style={{ textAlign: 'left', padding: '40px', maxWidth: '100%' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '16px', marginBottom: '32px', borderBottom: '1.5px solid rgba(26,26,26,0.18)', paddingBottom: '24px' }}>
              <div>
                <p className="eyebrow" style={{ display: 'inline-block' }}>Project Archives</p>
                <h1 style={{ margin: '12px 0 0', fontSize: '38px', fontFamily: '"Instrument Serif", Georgia, serif', textAlign: 'left', fontWeight: '400', letterSpacing: '-0.01em' }}>All Generated Sections</h1>
                <p className="hero-copy" style={{ margin: '8px 0 0', fontSize: '15px', textAlign: 'left', color: 'var(--muted)' }}>Search and manage your compiled Shopify Liquid files</p>
              </div>
              <button 
                type="button" 
                className="secondary-button" 
                onClick={() => {
                  setShowAllHistory(false);
                  setSearchQuery('');
                }}
              >
                ← Back to Generator
              </button>
            </div>

            {/* Search and Filters */}
            <div style={{ marginBottom: '24px', display: 'flex', gap: '12px' }}>
              <input 
                type="text" 
                placeholder="Search by section name, tag or status..." 
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                style={{
                  flex: 1,
                  padding: '12px 16px',
                  background: 'var(--card)',
                  border: '1.5px solid var(--ink)',
                  borderRadius: 'var(--radius)',
                  outline: 'none',
                  boxShadow: 'var(--shadow-hard-sm)',
                  fontSize: '14px',
                  color: 'var(--ink)'
                }}
              />
              {searchQuery && (
                <button 
                  type="button" 
                  className="clear-button" 
                  onClick={() => setSearchQuery('')}
                  style={{ borderRadius: 'var(--radius)' }}
                >
                  Clear
                </button>
              )}
            </div>

            <div className="previous-list">
              {filteredItems.map((item) => (
                <article key={item.id} className="previous-card" style={{ boxShadow: 'var(--shadow-hard-sm)' }}>
                  <div className="previous-task-left" style={{ flex: 1 }}>
                    <span className="previous-task-tag" style={{ fontSize: '16px', fontWeight: '600' }}>{item.name}</span>
                    <span className="previous-task-time">{item.updatedAt}</span>
                    <div style={{ fontSize: '11px', marginTop: '6px', color: '#6b6b6b' }}>
                      Status: <strong style={{ color: item.status === 'done' ? '#16a34a' : '#ea580c' }}>{item.status}</strong> | Cost: <strong>${Number(item.cost).toFixed(4)}</strong>
                    </div>
                  </div>
                  <div className="previous-task-actions" aria-label={`Actions for ${item.name}`} style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                    <button 
                      type="button" 
                      className="task-action-button"
                      onClick={() => window.open(`${API_BASE}/jobs/${item.id}/download/model`, '_blank')}
                    >
                      Download Original
                    </button>
                    {item.hasUserEdits && (
                      <button 
                        type="button" 
                        className="task-action-button"
                        onClick={() => window.open(`${API_BASE}/jobs/${item.id}/download/user`, '_blank')}
                        title="Download user edited files ZIP"
                      >
                        Download Edited
                      </button>
                    )}
                    
                    <label className="task-action-button" style={{ cursor: 'pointer', margin: 0, display: 'inline-flex', alignItems: 'center' }}>
                      Upload Edits
                      <input 
                        type="file" 
                        accept=".zip" 
                        style={{ display: 'none' }} 
                        onChange={(e) => handleUploadZip(item.id, e)} 
                      />
                    </label>

                    <button 
                      type="button" 
                      className="task-action-button task-action-button-emphasis"
                      onClick={() => openJobInIde(item.id)}
                      disabled={item.status === 'processing' || item.status === 'pending'}
                    >
                      {item.status === 'done' || item.hasUserEdits ? 'Open IDE' : item.status === 'failed' ? 'View Error' : 'Edit'}
                    </button>

                    <button 
                      type="button" 
                      className="task-action-button"
                      onClick={() => handleDeleteJob(item.id)}
                      style={{ backgroundColor: 'rgba(239, 68, 68, 0.1)', borderColor: '#ef4444', color: '#ef4444' }}
                      title="Delete job and all its associated files"
                    >
                      Delete
                    </button>
                  </div>
                </article>
              ))}
              {filteredItems.length === 0 && (
                <p style={{ textAlign: 'center', color: '#6b6b6b', padding: '36px 0' }}>No matching generation jobs found.</p>
              )}
            </div>
          </section>
        ) : (
          <>
            <section className="hero-card rise">
              <div className="hero-topline">
                <p className="eyebrow">Shopify section to code</p>
              </div>
              <h1>
                Upload a Shopify section image <span className="accent">and generate code</span> with one simple flow.
              </h1>
              <p className="hero-copy">
                Drag and drop a section screenshot or a full-page image, then generate Shopify code.
              </p>

              <div
                className={`drop-zone ${isDragging ? 'drop-zone-active' : ''}`}
                onDragEnter={(event) => { event.preventDefault(); setIsDragging(true) }}
                onDragOver={(event) => { event.preventDefault(); setIsDragging(true) }}
                onDragLeave={(event) => { event.preventDefault(); setIsDragging(false) }}
                onDrop={handleDrop}
              >
                <h2>Drag and drop your section image</h2>
                <p>or choose a section screenshot or a full-page image</p>
                <span className="drop-zone-note">Best fit for Shopify section images and full-page references.</span>

                <div className="drop-zone-actions">
                  <div className="tooltip-wrapper">
                    <button type="button" className="secondary-button" onClick={() => inputRef.current?.click()}>
                      Upload image
                    </button>
                    <div className="tooltip-box">
                      <div className="tooltip-content">
                        <span className="tooltip-title">Upload Section Image</span>
                        Upload your section image. For a more accurate layout/width, also upload a full page screenshot along with the section image.
                      </div>
                    </div>
                  </div>
                </div>

                <input
                  ref={inputRef}
                  type="file"
                  accept="image/*"
                  multiple
                  hidden
                  onChange={(event) => handleFiles(event.target.files)}
                />
              </div>

              {selectedFiles.length > 0 && (
                <>
                  <div className="selected-strip">
                    <div>
                      <span className="selected-label">Selected image</span>
                      <strong>{selectedLabel}</strong>
                    </div>
                    <div className="selected-strip-actions">
                      <span className="selected-count">{selectedFiles.length}</span>
                      <button type="button" className="clear-button" onClick={handleClearFiles}>
                        Clear
                      </button>
                    </div>
                  </div>

                  <div className="file-chip-list" aria-label="Selected files list">
                    {selectedPreviews.map((preview, index) => (
                      <div key={`${preview.file.name}-${index}`} className="file-chip">
                        <img className="file-chip-preview" src={preview.previewUrl} alt={preview.file.name} />
                        <div className="file-chip-content">
                          <strong>{preview.file.name}</strong>
                          <span>{Math.max(1, Math.round(preview.file.size / 1024))} KB</span>
                        </div>
                        <button
                          type="button"
                          className="file-chip-remove"
                          aria-label={`Remove ${preview.file.name}`}
                          onClick={() => handleRemoveFile(index)}
                        >
                          ×
                        </button>
                      </div>
                    ))}
                  </div>
                </>
              )}

              <div className="prompt-box">
                <h2 className="prompt-box-title">Add your instructions / prompt</h2>
                <p className="prompt-box-desc">Write your detailed requirements or upload an existing text prompt</p>

                <div className="prompt-header-center">
                  <div className="prompt-tabs-center">
                    <button
                      type="button"
                      className={`prompt-tab-btn ${showPromptBox ? 'active' : ''}`}
                      onClick={() => setShowPromptBox(!showPromptBox)}
                    >
                      <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M12 20h9" />
                        <path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z" />
                      </svg>
                      <span>{showPromptBox ? 'Close Prompt Editor' : 'Write Prompt'}</span>
                    </button>

                    <div className="tooltip-wrapper">
                      <button
                        type="button"
                        className="prompt-tab-btn"
                        onClick={() => promptFileInputRef.current?.click()}
                      >
                        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                          <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                          <polyline points="17 8 12 3 7 8" />
                          <line x1="12" x2="12" y1="3" y2="15" />
                        </svg>
                        <span>Upload Prompt</span>
                      </button>
                      <div className="tooltip-box">
                        <div className="tooltip-content">
                          <span className="tooltip-title">Upload Prompt File</span>
                          Add your custom instructions. Only .md and .txt files are allowed to be uploaded.
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                {uploadedFileName && (
                  <div className="uploaded-file-badge-center-wrapper">
                    <div className="uploaded-file-badge">
                      <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z" />
                        <path d="M14 2v4a2 2 0 0 0 2 2h4" />
                      </svg>
                      <span>{uploadedFileName}</span>
                      <button
                        type="button"
                        style={{ marginLeft: '4px', fontSize: '14px', lineHeight: 1, cursor: 'pointer', display: 'inline-flex', alignItems: 'center' }}
                        onClick={(e) => {
                          e.stopPropagation()
                          setUploadedFileName('')
                          setPrompt('')
                        }}
                        title="Clear uploaded prompt"
                      >
                        ×
                      </button>
                    </div>
                  </div>
                )}

                <input
                  ref={promptFileInputRef}
                  type="file"
                  accept=".txt,.md"
                  hidden
                  onChange={handlePromptFileUpload}
                />

                <div className={`prompt-textarea-wrapper ${showPromptBox ? 'open' : ''}`}>
                  <div className="prompt-textarea-inner">
                    <textarea
                      id="prompt-input"
                      value={prompt}
                      onChange={(event) => setPrompt(event.target.value)}
                      placeholder="Describe the Shopify section, style, and code you want generated... (Optional - a default prompt will be used if left blank)"
                      rows={5}
                    />
                  </div>
                </div>
              </div>

              <div className="generate-action-container">
                <button
                  type="button"
                  className="primary-button generate-main-btn"
                  onClick={handleGenerate}
                  disabled={selectedFiles.length === 0 || isGenerating}
                >
                  {isGenerating ? 'Generating...' : 'Generate Code →'}
                </button>
              </div>
            </section>

            <section className="previous-panel rise rise-2">
              <div className="previous-header">
                <div>
                  <p className="eyebrow eyebrow-muted">History</p>
                  <h3>Recent project actions</h3>
                </div>
                <button 
                  type="button" 
                  className="ghost-button" 
                  onClick={() => setShowAllHistory(true)}
                >
                  View all →
                </button>
              </div>

              <div className="previous-list">
                {previousItems.slice(0, 3).map((item) => (
                  <article key={item.id} className="previous-card">
                    <div className="previous-task-left" style={{ flex: 1 }}>
                      <span className="previous-task-tag">{item.name}</span>
                      <span className="previous-task-time">{item.updatedAt}</span>
                      <div style={{ fontSize: '11px', marginTop: '6px', color: '#6b6b6b' }}>
                        Status: <strong style={{ color: item.status === 'done' ? '#16a34a' : '#ea580c' }}>{item.status}</strong> | Cost: <strong>${Number(item.cost).toFixed(4)}</strong>
                      </div>
                    </div>
                    <div className="previous-task-actions" aria-label={`Actions for ${item.name}`} style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                      <button 
                        type="button" 
                        className="task-action-button"
                        onClick={() => window.open(`${API_BASE}/jobs/${item.id}/download/model`, '_blank')}
                      >
                        Download Original
                      </button>
                      {item.hasUserEdits && (
                        <button 
                          type="button" 
                          className="task-action-button"
                          onClick={() => window.open(`${API_BASE}/jobs/${item.id}/download/user`, '_blank')}
                          title="Download user edited files ZIP"
                        >
                          Download Edited
                        </button>
                      )}
                      
                      {/* Upload ZIP edits button */}
                      <label className="task-action-button" style={{ cursor: 'pointer', margin: 0, display: 'inline-flex', alignItems: 'center' }}>
                        Upload Edits
                        <input 
                          type="file" 
                          accept=".zip" 
                          style={{ display: 'none' }} 
                          onChange={(e) => handleUploadZip(item.id, e)} 
                        />
                      </label>

                      <button 
                        type="button" 
                        className="task-action-button task-action-button-emphasis"
                        onClick={() => openJobInIde(item.id)}
                        disabled={item.status === 'processing' || item.status === 'pending'}
                      >
                        {item.status === 'done' || item.hasUserEdits ? 'Open IDE' : item.status === 'failed' ? 'View Error' : 'Edit'}
                      </button>

                      <button 
                        type="button" 
                        className="task-action-button"
                        onClick={() => handleDeleteJob(item.id)}
                        style={{ backgroundColor: 'rgba(239, 68, 68, 0.1)', borderColor: '#ef4444', color: '#ef4444' }}
                        title="Delete job and all its associated files"
                      >
                        Delete
                      </button>
                    </div>
                  </article>
                ))}
                {previousItems.length === 0 && (
                  <p style={{ textAlign: 'center', color: '#6b6b6b', padding: '24px 0' }}>No previous generation jobs found. Create one above!</p>
                )}
              </div>
            </section>
          </>
        )}

        <footer className="site-footer">
          <span className="mono">© 2026 Section / Code</span>
          <span>Built for theme developers who ship.</span>
        </footer>
      </main>
    </div>
  )
}
