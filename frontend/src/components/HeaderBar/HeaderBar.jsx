import React from 'react';

/**
 * HeaderBar — Top title bar for the IDE layout.
 * 
 * Props:
 *   - jobLabel: string — Name/description tag for the job
 *   - totalCost: number — Session total cost USD
 *   - connectionStatus: "open" | "connecting" | "closed" | "error"
 *   - onBackToLanding: () => void — Switch view back to LandingPage
 */
export default function HeaderBar({ 
  jobLabel = 'loading...', 
  totalCost = 0, 
  connectionStatus = 'closed', 
  onBackToLanding, 
  onSave, 
  theme = 'dark', 
  onToggleTheme,
  showPreview = true,
  onTogglePreview
}) {
  const getStatusClass = () => {
    switch (connectionStatus) {
      case 'open': return 'header-bar__status--active';
      case 'connecting': return 'header-bar__status--connecting';
      case 'error': return 'header-bar__status--error';
      default: return 'header-bar__status--inactive';
    }
  };

  const getStatusTitle = () => {
    switch (connectionStatus) {
      case 'open': return 'Connected to backend streams';
      case 'connecting': return 'Connecting to socket server...';
      case 'error': return 'Connection failed';
      default: return 'Disconnected';
    }
  };

  return (
    <header className="header-bar" id="header-bar">
      {/* Left: Brand + Back Button */}
      <div className="header-bar__left" onClick={onBackToLanding} style={{ cursor: 'pointer' }} title="Go back to landing page">
        <svg
          className="header-bar__icon"
          width="18"
          height="18"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          strokeWidth="2.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        >
          <path d="M6 2L3 6v14a2 2 0 002 2h14a2 2 0 002-2V6l-3-4z" />
          <line x1="3" y1="6" x2="21" y2="6" />
          <path d="M16 10a4 4 0 01-8 0" />
        </svg>
        <span className="header-bar__title">Shopify Section IDE</span>
      </div>

      {/* Center: Current Job Label */}
      <div className="header-bar__center">
        <span className="header-bar__job-label">
          <span className="job-icon">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect>
              <line x1="8" y1="21" x2="16" y2="21"></line>
              <line x1="12" y1="17" x2="12" y2="21"></line>
            </svg>
          </span>
          {jobLabel}
        </span>
      </div>

      {/* Right: Save Button + Cost Ticker + Connection Status */}
      <div className="header-bar__right">
        {onTogglePreview && (
          <button
            type="button"
            className="header-bar__theme-toggle"
            onClick={onTogglePreview}
            title={showPreview ? 'Hide Preview Panel' : 'Show Preview Panel'}
          >
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" style={{ marginRight: '4px' }}>
              <rect x="2" y="3" width="20" height="14" rx="2" ry="2" />
              <line x1="12" y1="3" x2="12" y2="17" />
            </svg>
            {showPreview ? 'Hide Preview' : 'Show Preview'}
          </button>
        )}
        {onToggleTheme && (
          <button
            type="button"
            className="header-bar__theme-toggle"
            onClick={onToggleTheme}
            title={theme === 'dark' ? 'Switch to Cream Theme' : 'Switch to Dark Theme'}
          >
            {theme === 'dark' ? (
              <>
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" style={{ marginRight: '4px' }}>
                  <circle cx="12" cy="12" r="5"></circle>
                  <line x1="12" y1="1" x2="12" y2="3"></line>
                  <line x1="12" y1="21" x2="12" y2="23"></line>
                  <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line>
                  <line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>
                  <line x1="1" y1="12" x2="3" y2="12"></line>
                  <line x1="21" y1="12" x2="23" y2="12"></line>
                  <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line>
                  <line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line>
                </svg>
                Cream Theme
              </>
            ) : (
              <>
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" style={{ marginRight: '4px' }}>
                  <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>
                </svg>
                Dark Theme
              </>
            )}
          </button>
        )}
        {onSave && (
          <button 
            type="button" 
            className="header-bar__save-btn" 
            onClick={onSave}
            title="Save changes and train vector model"
          >
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" style={{ marginRight: '4px' }}>
              <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"></path>
              <polyline points="17 21 17 13 7 13 7 21"></polyline>
              <polyline points="7 3 7 8 15 8"></polyline>
            </svg>
            Save Changes
          </button>
        )}
        <span className="header-bar__cost" title="Job cumulative api spend">
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
            <circle cx="12" cy="12" r="10" />
            <path d="M12 6v12M8 10h8M8 14h8" />
          </svg>
          ${Number(totalCost).toFixed(4)}
        </span>
        <span 
          className={`header-bar__status ${getStatusClass()}`} 
          title={getStatusTitle()} 
        />
      </div>
    </header>
  );
}
