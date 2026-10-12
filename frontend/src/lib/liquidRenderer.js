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
        if (files[cleanPath] !== undefined) return files[cleanPath];
        if (files[path] !== undefined) return files[path];
        if (files[`snippets/${cleanPath}`] !== undefined) return files[`snippets/${cleanPath}`];
        if (files[`sections/${cleanPath}`] !== undefined) return files[`sections/${cleanPath}`];
        return '';
      },
      readFile: async (path) => {
        const cleanPath = path.endsWith('.liquid') ? path : `${path}.liquid`;
        if (files[cleanPath] !== undefined) return files[cleanPath];
        if (files[path] !== undefined) return files[path];
        if (files[`snippets/${cleanPath}`] !== undefined) return files[`snippets/${cleanPath}`];
        if (files[`sections/${cleanPath}`] !== undefined) return files[`sections/${cleanPath}`];
        return '';
      },
      existsSync: (path) => {
        const cleanPath = path.endsWith('.liquid') ? path : `${path}.liquid`;
        return files[cleanPath] !== undefined || 
               files[path] !== undefined || 
               files[`snippets/${cleanPath}`] !== undefined || 
               files[`sections/${cleanPath}`] !== undefined;
      },
      exists: async (path) => {
        const cleanPath = path.endsWith('.liquid') ? path : `${path}.liquid`;
        return files[cleanPath] !== undefined || 
               files[path] !== undefined || 
               files[`snippets/${cleanPath}`] !== undefined || 
               files[`sections/${cleanPath}`] !== undefined;
      },
      resolve: (root, file) => {
        return file;
      }
    }
  });

  // Pre-process templateContent to strip custom block tags before parsing
  let cleanTemplate = templateContent || '';
  cleanTemplate = cleanTemplate.replace(/{%\s*schema\s*%}[\s\S]*?{%\s*endschema\s*%}/g, '');
  cleanTemplate = cleanTemplate.replace(/{%\s*stylesheet\s*%}[\s\S]*?{%\s*endstylesheet\s*%}/g, '');
  cleanTemplate = cleanTemplate.replace(/{%\s*javascript\s*%}[\s\S]*?{%\s*endjavascript\s*%}/g, '');
  cleanTemplate = cleanTemplate.replace(/{%\s*style\s*%}[\s\S]*?{%\s*endstyle\s*%}/g, '');

  // Register Shopify tags as fallback and standard Shopify tags
  const registerIgnoreBlockTag = (tagName, endTagName) => {
    engine.registerTag(tagName, {
      parse: function(token, remainTokens) {
        this.templates = [];
        while (remainTokens.length) {
          let t = remainTokens.shift();
          if (t.name === endTagName) return;
          this.templates.push(t);
        }
      },
      render: function() {
        return '';
      }
    });
  };

  registerIgnoreBlockTag('schema', 'endschema');
  registerIgnoreBlockTag('stylesheet', 'endstylesheet');
  registerIgnoreBlockTag('javascript', 'endjavascript');
  registerIgnoreBlockTag('style', 'endstyle');
  registerIgnoreBlockTag('form', 'endform');
  registerIgnoreBlockTag('paginate', 'endpaginate');

  engine.registerTag('section', {
    parse: function() {},
    render: function() { return ''; }
  });

  // Register common Shopify filters
  engine.registerFilter('asset_url', (v) => v);
  engine.registerFilter('stylesheet_tag', (v) => `<link href="${v}" rel="stylesheet">`);
  engine.registerFilter('script_tag', (v) => `<script src="${v}"></script>`);
  engine.registerFilter('image_url', (v) => v || '');
  engine.registerFilter('t', (v) => v);
  engine.registerFilter('placeholder_svg_tag', (v, className) => {
    return `<svg class="${className || ''}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" style="background:#e5e7eb; width:100%; height:100%; min-height:150px;"><rect width="100%" height="100%" fill="#e5e7eb"/><text x="50%" y="50%" dominant-baseline="middle" text-anchor="middle" font-size="8" fill="#4b5563" font-family="sans-serif">${v || 'Placeholder'}</text></svg>`;
  });
  engine.registerFilter('image_tag', (url, ...args) => {
    if (!url) return '';
    if (typeof url === 'string' && url.trim().startsWith('<img')) return url;
    let alt = '';
    let styles = 'width: 100%; height: auto; display: block;';
    let loading = 'lazy';
    if (args && args.length > 0) {
      const options = args[0];
      if (options && typeof options === 'object') {
        if (options.alt) alt = options.alt;
        if (options.style) styles = options.style;
        if (options.loading) loading = options.loading;
      }
    }
    return `<img src="${url}" alt="${alt}" loading="${loading}" style="${styles}" />`;
  });

  try {
    return await engine.parseAndRender(cleanTemplate, context);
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
