/**
 * MockContextBuilder — reads schema.json and generates mock section.settings
 * for the live preview LiquidJS renderer.
 *
 * Function:
 *   buildMockContext(schemaJson: string) → { section: { settings: {...}, id: "preview" } }
 *
 * Mock value mapping:
 *   text         → "Sample heading text"
 *   richtext     → "<p>Sample paragraph content</p>"
 *   image_picker → null (placeholder)
 *   color        → "#000000"
 *   range        → midpoint of min/max
 *   checkbox     → true
 *   select       → first option value
 *   url          → "#"
 */

// TODO: Implement buildMockContext() function
// TODO: Parse schema JSON and generate mock values per setting type
// TODO: Handle blocks if present

export {}
