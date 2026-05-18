let zoomLevel = 1

function refreshPreview() {
    const html = getEditorContent()
    const iframe = document.getElementById('previewFrame')

    iframe.srcdoc = `
<!DOCTYPE html>
<html lang="en">
<head>
<style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 100%; min-height: 100%; background: #dfe6ee; font-family: Arial, sans-serif; overflow: visible; }
    body { padding: 40px; }
    .preview-canvas { width: max-content; min-width: 1400px; }
    .certificate-page {
        position: relative; width: 1200px; height: 850px; overflow: hidden;
        background-size: cover !important; background-position: center !important;
        background-repeat: no-repeat !important; background-color: white;
        box-shadow: 0 0 25px rgba(0,0,0,0.2);
    }
    .editable {
        position: absolute; min-width: 40px; min-height: 20px; padding: 2px 4px; color: #000;
    }
    .editable:hover { outline: 1px dashed #0d6efd; }
    img { max-width: 100%; display: block; }
</style>
</head>
<body>
<div class="preview-canvas">${html}</div>
</body>
</html>`
}

function zoomIn() {
    zoomLevel = Math.min(zoomLevel + 0.1, 2)
    applyZoom()
}

function zoomOut() {
    zoomLevel = Math.max(zoomLevel - 0.1, 0.3)
    applyZoom()
}

function zoomReset() {
    zoomLevel = 1
    applyZoom()
}

function applyZoom() {
    const container = document.getElementById('zoomContainer')
    const label = document.getElementById('zoomLabel')
    container.style.transform = `scale(${zoomLevel})`
    label.textContent = Math.round(zoomLevel * 100) + '%'
}

function setBackground(imageUrl) {
    const current = getEditorContent()
    const updated = current.replace(
        '<div class="certificate-page"',
        `<div class="certificate-page" style="background-image:url('${imageUrl}')"`
    )
    setEditorContent(updated)
}

function setPreviewBackground(color) {
    const current = getEditorContent()
    const updated = current.replace(
        '<div class="certificate-page"',
        `<div class="certificate-page" style="background:${color};"`
    )
    setEditorContent(updated)
}
