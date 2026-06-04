import { useEffect, useMemo, useRef, useState } from 'react'
import LoadingAnimation from '../components/LoadingAnimation'

const initialPreviousItems = [
  { id: 1, name: 'Homepage banner redesign', updatedAt: '2 hours ago' },
]

interface LandingPageProps {
  onGenerationComplete?: () => void
  showNotification?: (message: string, type: 'success' | 'error') => void
}

export default function LandingPage({ onGenerationComplete, showNotification }: LandingPageProps) {
  const inputRef = useRef<HTMLInputElement>(null)
  const promptFileInputRef = useRef<HTMLInputElement>(null)
  const [selectedFiles, setSelectedFiles] = useState<File[]>([])
  const [prompt, setPrompt] = useState('')
  const [showPromptBox, setShowPromptBox] = useState(false)
  const [uploadedFileName, setUploadedFileName] = useState('')
  const [isDragging, setIsDragging] = useState(false)
  const [isGenerating, setIsGenerating] = useState(false)
  const [apiDone, setApiDone] = useState(false)
  const [animationDone, setAnimationDone] = useState(false)
  const [previousItems] = useState(initialPreviousItems)

  const handlePromptFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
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
      const text = e.target?.result as string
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
    const handlePaste = (event: ClipboardEvent) => {
      const items = event.clipboardData?.items
      if (!items) return

      const pastedFiles: File[] = []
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

  // Synchronize API response and 25-second animation completion before redirecting
  useEffect(() => {
    if (apiDone && animationDone) {
      setIsGenerating(false)
      setApiDone(false)
      setAnimationDone(false)
      if (onGenerationComplete) {
        onGenerationComplete()
      }
    }
  }, [apiDone, animationDone, onGenerationComplete])

  const selectedLabel = useMemo(() => {
    if (selectedFiles.length === 0) return 'No image selected yet'
    if (selectedFiles.length === 1) return selectedFiles[0].name
    return `${selectedFiles.length} files selected`
  }, [selectedFiles])

  const handleFiles = (files: FileList | null) => {
    if (!files || files.length === 0) return
    const nextFiles = Array.from(files).filter((file) => file.type.startsWith('image/'))
    setSelectedFiles(nextFiles)
  }

  const handleDrop = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    setIsDragging(false)
    handleFiles(event.dataTransfer.files)
  }

  const handleGenerate = async () => {
    if (selectedFiles.length === 0) return
    setIsGenerating(true)
    setApiDone(false)
    setAnimationDone(false)
    
    const formData = new FormData()
    selectedFiles.forEach((file) => {
      formData.append('images', file)
    })
    
    const finalPrompt = prompt.trim() || 'Create a clean, fully responsive, and highly customizable Shopify section based on this image. Include all necessary schema settings, presets, blocks, styles, and liquid logic in a single section file.'
    formData.append('user_prompt', finalPrompt)

    try {
      const response = await fetch('http://localhost:8000/generate', {
        method: 'POST',
        body: formData,
      })
      
      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`)
      }
      
      const data = await response.json()
      console.log("Job generated:", data)
      if (showNotification) {
        showNotification(`Job Created! ID: ${data.job_id}`, 'success')
      }
      
      // Mark API as complete (animation completes redirect)
      setApiDone(true)
    } catch (error) {
      console.error("Error generating job", error)
      if (showNotification) {
        showNotification("Failed to generate job.", 'error')
      }
      setIsGenerating(false)
    }
  }

  const handleClearFiles = () => {
    setSelectedFiles([])
    if (inputRef.current) inputRef.current.value = ''
  }

  const handleRemoveFile = (indexToRemove: number) => {
    setSelectedFiles((currentFiles) => currentFiles.filter((_, index) => index !== indexToRemove))
  }

  return (
    <div className="app-shell">
      {isGenerating && <LoadingAnimation onComplete={() => setAnimationDone(true)} />}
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
        <nav className="site-nav">
          <a href="#" className="ghost-button">Docs</a>
          <a href="#" className="ghost-button">Examples</a>
          <a href="#" className="ghost-button">Pricing</a>
        </nav>
      </header>

      <main className="upload-page">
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
            <button type="button" className="ghost-button">View all →</button>
          </div>

          <div className="previous-list">
            {previousItems.map((item) => (
              <article key={item.id} className="previous-card">
                <div className="previous-task-left">
                  <span className="previous-task-tag">{item.name}</span>
                  <span className="previous-task-time">{item.updatedAt}</span>
                </div>
                <div className="previous-task-actions" aria-label={`Actions for ${item.name}`}>
                  <button type="button" className="task-action-button">Download</button>
                  <button type="button" className="task-action-button">Upload</button>
                  <button type="button" className="task-action-button task-action-button-emphasis">Edit</button>
                </div>
              </article>
            ))}
          </div>
        </section>

        <footer className="site-footer">
          <span className="mono">© 2026 Section / Code</span>
          <span>Built for theme developers who ship.</span>
        </footer>
      </main>
    </div>
  )
}
