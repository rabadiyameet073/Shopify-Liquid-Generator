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
  const [selectedFiles, setSelectedFiles] = useState<File[]>([])
  const [prompt, setPrompt] = useState('')
  const [isDragging, setIsDragging] = useState(false)
  const [isGenerating, setIsGenerating] = useState(false)
  const [apiDone, setApiDone] = useState(false)
  const [animationDone, setAnimationDone] = useState(false)
  const [previousItems] = useState(initialPreviousItems)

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
    formData.append('user_prompt', prompt)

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
              <button type="button" className="secondary-button" onClick={() => inputRef.current?.click()}>
                Upload image
              </button>
              <button
                type="button"
                className="primary-button"
                onClick={handleGenerate}
                disabled={selectedFiles.length === 0 || prompt.trim() === '' || isGenerating}
              >
                {isGenerating ? 'Generating...' : 'Generate Code →'}
              </button>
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

          <div className="prompt-box">
            <label htmlFor="prompt-input">Write your prompt</label>
            <textarea
              id="prompt-input"
              value={prompt}
              onChange={(event) => setPrompt(event.target.value)}
              placeholder="Describe the Shopify section, style, and code you want generated..."
              rows={5}
            />
          </div>

          <div className="selected-strip">
            <div>
              <span className="selected-label">Selected image</span>
              <strong>{selectedLabel}</strong>
            </div>
            <div className="selected-strip-actions">
              <span className="selected-count">{selectedFiles.length}</span>
              {selectedFiles.length > 0 ? (
                <button type="button" className="clear-button" onClick={handleClearFiles}>
                  Clear
                </button>
              ) : null}
            </div>
          </div>

          {selectedFiles.length > 0 ? (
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
          ) : null}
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
