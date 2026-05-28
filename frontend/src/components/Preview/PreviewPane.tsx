/**
 * PreviewPane Component — right panel iframe that renders Liquid templates.
 *
 * Props:
 *   - files: Record<string, string> — all file contents
 *   - schemaContext: object — mock Shopify context from MockContextBuilder
 *   - onSaveToModel(): void — callback for Save to Model button
 *   - totalCost: number — job cost for display
 *   - totalTokens: number — token count for display
 *
 * Features:
 *   - Sandboxed iframe with sandbox="allow-scripts"
 *   - Auto-refresh on every save event
 *   - Manual refresh button as fallback
 *   - Viewport switcher (Mobile/Tablet/Desktop)
 *   - Save to Model button
 *   - Cost summary display
 *
 * Rendering flow:
 *   1. Render .liquid through LiquidJS with mock data
 *   2. Wrap .css in <style> block
 *   3. Wrap .js in <script> block
 *   4. Combine into full HTML page → set as iframe.srcdoc
 */

// TODO: Import LiquidJS renderer
// TODO: Implement PreviewPane component
// TODO: Regenerate iframe srcdoc on file changes

export default function PreviewPane() {
  return (
    <div className="preview-pane">
      {/* TODO: Viewport switcher buttons */}
      {/* TODO: Preview iframe */}
      {/* TODO: Save to Model button */}
      {/* TODO: Cost summary */}
    </div>
  )
}
