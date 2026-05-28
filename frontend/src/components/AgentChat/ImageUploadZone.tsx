/**
 * ImageUploadZone Component — drag-and-drop image upload area in the chat.
 *
 * Props:
 *   - onFileSelected(file: File): void
 *   - label: string — e.g. "Upload component screenshot"
 *   - accept: string — file types, default "image/png,image/jpeg,image/webp"
 *
 * Features:
 *   - Drag-and-drop with visual feedback (highlight border on dragover)
 *   - Click-to-browse (opens system file picker)
 *   - Accepts PNG, JPG, WEBP only
 *   - Shows thumbnail preview of selected image
 *   - Shows file name and file size below thumbnail
 */

// TODO: Implement ImageUploadZone with drag-and-drop + click-to-browse
// TODO: Show thumbnail preview after selection

export default function ImageUploadZone() {
  return (
    <div className="image-upload-zone">
      {/* TODO: Drop zone with drag-and-drop handlers */}
      {/* TODO: Thumbnail preview */}
      {/* TODO: File name + size display */}
    </div>
  )
}
