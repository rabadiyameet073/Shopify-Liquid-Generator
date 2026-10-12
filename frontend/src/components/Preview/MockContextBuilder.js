/**
 * MockContextBuilder — reads schema.json and generates mock section.settings
 * and section.blocks for the live preview LiquidJS renderer.
 */

/**
 * Builds mock context for rendering Liquid sections.
 * 
 * @param {string | object} schemaJson 
 * @returns {object} { section: { settings: {...}, blocks: [...], id: "preview-section" } }
 */
export function buildMockContext(schemaJson) {
  const context = {
    section: {
      id: 'preview-section',
      settings: {},
      blocks: []
    }
  };

  if (!schemaJson) return context;

  try {
    const schema = typeof schemaJson === 'string' ? JSON.parse(schemaJson) : schemaJson;
    const settings = schema.settings || [];

    // 1. Mock Settings
    settings.forEach((setting) => {
      if (!setting.id) return;

      // Use default value if specified
      if (setting.default !== undefined) {
        context.section.settings[setting.id] = setting.default;
        return;
      }

      // Fallback based on setting type
      switch (setting.type) {
        case 'text':
          context.section.settings[setting.id] = `Sample ${setting.label || setting.id} text`;
          break;
        case 'richtext':
          context.section.settings[setting.id] = `<p>Sample paragraph content for ${setting.label || setting.id}</p>`;
          break;
        case 'image_picker':
          context.section.settings[setting.id] = 'https://images.unsplash.com/photo-1508672019048-805c876b67e2?auto=format&fit=crop&w=800&q=80';
          break;
        case 'color':
          context.section.settings[setting.id] = '#d4502a'; // Use theme accent color as default
          break;
        case 'range':
          const min = setting.min !== undefined ? setting.min : 0;
          const max = setting.max !== undefined ? setting.max : 100;
          context.section.settings[setting.id] = Math.round((min + max) / 2);
          break;
        case 'checkbox':
          context.section.settings[setting.id] = true;
          break;
        case 'select':
          if (setting.options && setting.options.length > 0) {
            context.section.settings[setting.id] = setting.options[0].value;
          } else {
            context.section.settings[setting.id] = '';
          }
          break;
        case 'url':
          context.section.settings[setting.id] = '#';
          break;
        default:
          context.section.settings[setting.id] = '';
      }
    });

    // 2. Mock Blocks (create 2 blocks per block type definition)
    if (schema.blocks && schema.blocks.length > 0) {
      schema.blocks.forEach((blockType, blockIndex) => {
        for (let i = 1; i <= 2; i++) {
          const mockBlock = {
            id: `mock-block-${blockType.type}-${i}-${blockIndex}`,
            type: blockType.type,
            settings: {}
          };

          (blockType.settings || []).forEach((setting) => {
            if (!setting.id) return;
            if (setting.default !== undefined) {
              mockBlock.settings[setting.id] = setting.default;
              return;
            }
            switch (setting.type) {
              case 'text':
                mockBlock.settings[setting.id] = `${blockType.name || blockType.type} ${i} Heading`;
                break;
              case 'richtext':
                mockBlock.settings[setting.id] = `<p>This is the content description of block item number ${i}.</p>`;
                break;
              case 'image_picker':
                mockBlock.settings[setting.id] = `https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=800&q=80`;
                break;
              case 'color':
                mockBlock.settings[setting.id] = '#1a1a1a';
                break;
              case 'range':
                const min = setting.min !== undefined ? setting.min : 0;
                const max = setting.max !== undefined ? setting.max : 100;
                mockBlock.settings[setting.id] = Math.round((min + max) / 2);
                break;
              case 'checkbox':
                mockBlock.settings[setting.id] = true;
                break;
              case 'select':
                if (setting.options && setting.options.length > 0) {
                  mockBlock.settings[setting.id] = setting.options[0].value;
                } else {
                  mockBlock.settings[setting.id] = '';
                }
                break;
              case 'url':
                mockBlock.settings[setting.id] = '#';
                break;
              default:
                mockBlock.settings[setting.id] = '';
            }
          });

          context.section.blocks.push(mockBlock);
        }
      });
    }

  } catch (error) {
    console.error('Error parsing schema JSON for mock context:', error);
  }

  return context;
}
