import { Liquid } from 'liquidjs';

/**
 * Renders a .liquid template using LiquidJS with mock section settings.
 * Resolves snippets and nested templates from the workspace files dictionary.
 * 
 * @param {string} templateContent
 * @param {object} context
 * @param {Record<string, string>} files
 * @returns {Promise<string>}
 */
export async function renderLiquid(templateContent, context, files = {}) {
  const engine = new Liquid({
    fs: {
      readFileSync: (path) => {
        const cleanPath = path.endsWith('.liquid') ? path : `${path}.liquid`;
        return files[cleanPath] || files[path] || '';
      },
      readFile: async (path) => {
        const cleanPath = path.endsWith('.liquid') ? path : `${path}.liquid`;
        return files[cleanPath] || files[path] || '';
      },
      existsSync: (path) => {
        const cleanPath = path.endsWith('.liquid') ? path : `${path}.liquid`;
        return files[cleanPath] !== undefined || files[path] !== undefined;
      },
      exists: async (path) => {
        const cleanPath = path.endsWith('.liquid') ? path : `${path}.liquid`;
        return files[cleanPath] !== undefined || files[path] !== undefined;
      },
      resolve: (root, file) => {
        return file;
      }
    }
  });

  try {
    return await engine.parseAndRender(templateContent, context);
  } catch (error) {
    console.error('LiquidJS Render Error:', error);
    return `<div style="color: #ef4444; padding: 16px; border: 1.5px solid #ef4444; background: #fee2e2; font-family: monospace;">
      <strong>LiquidJS Render Error:</strong>
      <pre>${error.message}</pre>
    </div>
    ${templateContent}`;
  }
}

/**
 * Combines rendered Liquid + CSS + JS into a full HTML page for iframe srcdoc.
 * 
 * @param {string} liquidContent 
 * @param {string} cssContent 
 * @param {string} jsContent 
 * @param {object} context 
 * @returns {string} HTML payload
 */
export function buildPreviewHtml(liquidContent, cssContent, jsContent, context = {}) {
  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <style>
    /* Reset and default styles */
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      color: #1a1a1a;
      background-color: #ffffff;
      padding: 0;
      overflow-x: hidden;
    }
    ${cssContent || ''}
  </style>
</head>
<body>
  ${liquidContent || ''}
  
  <script>
    try {
      ${jsContent || ''}
    } catch (e) {
      console.error("Javascript execution error in Shopify Section Preview:", e);
    }
  </script>
</body>
</html>`;
}
