import { useState, useEffect, useCallback } from 'react'
import LandingPage from './pages/LandingPage'
import Ide from './pages/ide'

function App() {
  const [view, setView] = useState('upload')
  const [jobId, setJobId] = useState(null)
  const [notification, setNotification] = useState(null)

  useEffect(() => {
    if (notification) {
      const timer = setTimeout(() => {
        setNotification(null)
      }, 4000)
      return () => clearTimeout(timer)
    }
  }, [notification])

  const showNotification = useCallback((message, type) => {
    setNotification({ message, type })
  }, [])

  return (
    <>
      {notification && (
        <div className={`global-toast ${notification.type}`}>
          <div className="toast-content">
            <span className="toast-icon">{notification.type === 'success' ? '✦' : '✕'}</span>
            <span className="toast-message">{notification.message}</span>
          </div>
          <button className="toast-close" onClick={() => setNotification(null)}>×</button>
        </div>
      )}
      {view === 'ide' ? (
        <Ide 
          jobId={jobId} 
          onBackToLanding={() => {
            setView('upload')
            setJobId(null)
          }} 
          showNotification={showNotification} 
        />
      ) : (
        <LandingPage 
          onGenerationComplete={(id) => {
            setJobId(id)
            setView('ide')
          }} 
          showNotification={showNotification} 
        />
      )}
    </>
  )
}

export default App
