import React, { useState, useEffect, useCallback } from 'react';
import { renderLiquid, buildPreviewHtml } from '../../lib/liquidRenderer';
import { buildMockContext } from './MockContextBuilder';

const viewportWidths = {
  mobile: '375px',
  tablet: '768px',
  desktop: '100%'
};

/**
 * PreviewPane Component — renders Shopify Liquid templates with mock data.
 * 
 * Props:
 *   - files: Record<string, string> — all file contents
 *   - onSaveToModel: () => Promise<object> — trigger save to model backend
 *   - totalCost: number — total cost for display
 *   - totalTokens: number — total tokens for display
 */
export default function PreviewPane({
  files = {},
  onSaveToModel,
  totalCost = 0,
  totalTokens = 0
}) {
  const [viewport, setViewport] = useState('desktop');
  const [renderedHtml, setRenderedHtml] = useState('');
  const [isCompiling, setIsCompiling] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  // Core compiling logic
  const compilePreview = useCallback(async () => {
    setIsCompiling(true);
    try {
      const filePaths = Object.keys(files);
      if (filePaths.length === 0) {
        setRenderedHtml('<div style="padding: 24px; color: #666; text-align: center; font-family: sans-serif;">No files to render yet.</div>');
        return;
      }

      // Find relevant files
      const liquidPath = filePaths.find((p) => p.startsWith('sections/') && p.endsWith('.liquid')) || 
                         filePaths.find((p) => p.endsWith('.liquid')) || '';
      const cssPath = filePaths.find((p) => p.endsWith('.css')) || '';
      const jsPath = filePaths.find((p) => p.endsWith('.js')) || '';
      const schemaPath = filePaths.find((p) => p.endsWith('.json')) || '';

      const liquidContent = files[liquidPath] || '';
      const cssContent = files[cssPath] || '';
      const jsContent = files[jsPath] || '';
      let schemaContent = files[schemaPath] || '{}';

      // Parse inline {% schema %} if schema file is missing
      if (!schemaContent || schemaContent === '{}') {
        const schemaMatch = liquidContent.match(/{%\s*schema\s*%}([\s\S]*?){%\s*endschema\s*%}/);
        if (schemaMatch && schemaMatch[1]) {
          schemaContent = schemaMatch[1].trim();
        }
      }

      // Build mock settings and blocks context
      const mockContext = buildMockContext(schemaContent);

      // Compile and bundle
      const renderedBody = await renderLiquid(liquidContent, mockContext, files);
      const payloadHtml = buildPreviewHtml(renderedBody, cssContent, jsContent, mockContext);
      
      setRenderedHtml(payloadHtml);
    } catch (err) {
      console.error('Compilation failed:', err);
      setRenderedHtml(`<div style="color: #ef4444; padding: 24px; font-family: monospace;">
        <h3>Preview Rendering Failure</h3>
        <p>${err.message}</p>
      </div>`);
    } finally {
      setIsCompiling(false);
    }
  }, [files]);

  // Compile on initial mount or when files change
  useEffect(() => {
    compilePreview();
  }, [files, compilePreview]);

  const handleSave = async () => {
    if (!onSaveToModel) return;
    setIsSaving(true);
    try {
      await onSaveToModel();
    } catch (error) {
      console.error('Save to model failed:', error);
    } finally {
      setIsSaving(false);
    }
  };

  const handleOpenInNewTab = () => {
    const newWindow = window.open();
    if (newWindow) {
      newWindow.document.write(renderedHtml);
      newWindow.document.close();
    }
  };

  return (
    <div className="preview-pane" id="preview-pane">
      {/* Toolbar */}
      <div className="preview-pane__toolbar">
        {/* Viewport Switcher */}
        <div className="viewport-switcher">
          <button
            type="button"
            className={`viewport-btn ${viewport === 'mobile' ? 'viewport-btn--active' : ''}`}
            onClick={() => setViewport('mobile')}
            title="Mobile (375px)"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <rect x="5" y="2" width="14" height="20" rx="2" ry="2"></rect>
              <line x1="12" y1="18" x2="12.01" y2="18"></line>
            </svg>
            Mobile
          </button>
          <button
            type="button"
            className={`viewport-btn ${viewport === 'tablet' ? 'viewport-btn--active' : ''}`}
            onClick={() => setViewport('tablet')}
            title="Tablet (768px)"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <rect x="4" y="2" width="16" height="20" rx="2" ry="2"></rect>
              <line x1="12" y1="18" x2="12.01" y2="18"></line>
            </svg>
            Tablet
          </button>
          <button
            type="button"
            className={`viewport-btn ${viewport === 'desktop' ? 'viewport-btn--active' : ''}`}
            onClick={() => setViewport('desktop')}
            title="Desktop (100%)"
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect>
              <line x1="8" y1="21" x2="16" y2="21"></line>
              <line x1="12" y1="17" x2="12" y2="21"></line>
            </svg>
            Desktop
          </button>
        </div>

        {/* Actions */}
        <div className="preview-pane__actions">
          <button
            type="button"
            className="preview-action-btn"
            onClick={handleOpenInNewTab}
            title="Open preview in a new tab"
          >
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" style={{ marginRight: '4px' }}>
              <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path>
              <polyline points="15 3 21 3 21 9"></polyline>
              <line x1="10" y1="14" x2="21" y2="3"></line>
            </svg>
            Open Tab
          </button>
          <button 
            type="button"
            className="preview-action-btn" 
            onClick={compilePreview}
            disabled={isCompiling}
            title="Force refresh compilation"
          >
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" className={isCompiling ? 'spin-animation' : ''}>
              <polyline points="23 4 23 10 17 10" />
              <path d="M20.49 15a9 9 0 11-2.12-9.36L23 10" />
            </svg>
            {isCompiling ? 'Compiling...' : 'Refresh'}
          </button>
          <button 
            type="button"
            className="preview-action-btn preview-action-btn--primary" 
            onClick={handleSave}
            disabled={isSaving}
            title="Save edits to retrain Vector model"
          >
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5">
              <path d="M19 21H5a2 2 0 01-2-2V5a2 2 0 012-2h11l5 5v11a2 2 0 01-2 2z" />
              <polyline points="17 21 17 13 7 13 7 21" />
              <polyline points="7 3 7 8 15 8" />
            </svg>
            {isSaving ? 'Saving...' : 'Save to Model'}
          </button>
        </div>
      </div>

      {/* Frame Container */}
      <div className="preview-pane__content">
        <div
          className="preview-frame-wrapper"
          style={{ width: viewportWidths[viewport] }}
        >
          <iframe
            srcDoc={renderedHtml}
            sandbox="allow-scripts"
            title="Liquid Section Live Preview"
            id="preview-iframe"
          />
        </div>
      </div>

      {/* Bottom Summary details */}
      <div className="preview-pane__statusbar">
        <span>Session Tokens: <strong>{Number(totalTokens).toLocaleString()}</strong></span>
        <span>Est. Cost: <strong>${Number(totalCost).toFixed(4)}</strong></span>
      </div>
    </div>
  );
}
