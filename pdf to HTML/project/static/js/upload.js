async function uploadPDF() {
    const fileInput = document.getElementById('pdfUpload')

    if (!fileInput.files.length) {
        alert('Please select a PDF file first')
        return
    }

    const formData = new FormData()
    formData.append('pdf', fileInput.files[0])

    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        })

        const data = await response.json()

        if (data.error) {
            alert('Upload failed: ' + data.error)
            return
        }

        setEditorContent(data.html)
    } catch (err) {
        alert('Upload failed: ' + err.message)
    }
}

async function exportPDF() {
    const html = getEditorContent()

    try {
        const response = await fetch('/export', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ html })
        })

        const data = await response.json()

        if (data.error) {
            alert('Export failed: ' + data.error)
            return
        }

        window.open(data.url)

    } catch (err) {
        alert('Export failed: ' + err.message)
    }
}
