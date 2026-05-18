document.addEventListener('DOMContentLoaded', () => {

    // Load saved state
    if (loadState() && state.pdfFile) {
        setBackground(state.image_url, state.pageWidth, state.pageHeight)
        document.getElementById('projectSection').style.display = 'block'
        renderAll()
    }

    // Upload handler
    document.getElementById('pdfUpload').addEventListener('change', async (e) => {
        const file = e.target.files[0]
        if (!file) return

        const formData = new FormData()
        formData.append('pdf', file)

        try {
            const res = await fetch('/upload-pdf', { method: 'POST', body: formData })
            const data = await res.json()

            if (data.error) { alert(data.error); return }

            state.pdfFile = data.pdf_file
            state.dpi = data.dpi
            state.image_url = data.image_url
            state.pageWidth = data.width
            state.pageHeight = data.height

            setBackground(data.image_url, data.width, data.height)
            document.getElementById('projectSection').style.display = 'block'
            document.getElementById('canvasTitle').textContent = `${data.width} × ${data.height} px`
            saveState()

        } catch (err) {
            alert('Upload failed: ' + err.message)
        }
    })

})


function setAppMode(mode) {
    state.mode = mode
    renderAll()
}


// ─── EyeDropper ────────────────────────────────────────────────────────────
async function pickColor(key) {
    if (!window.EyeDropper) {
        alert('EyeDropper not supported in this browser. Use Chrome 95+.')
        return
    }
    try {
        const dropper = new EyeDropper()
        const result = await dropper.open()
        const color = result.sRGBHex

        // Update field state
        updateSelectedField(key, color)

        // Sync the color input in the panel
        const inputId = key === 'color' ? 'propColor' : 'propBgColor'
        const input = document.getElementById(inputId)
        if (input) input.value = color

    } catch (e) {
        // User cancelled — no error needed
        console.log('EyeDropper cancelled')
    }
}


// ─── PDF Rendering ─────────────────────────────────────────────────────────
async function renderFillablePDF() {
    _renderPdf('/render-pdf')
}

async function renderFinalPDF() {
    _renderPdf('/render-final')
}

async function _renderPdf(endpoint) {
    if (state.fields.length === 0) {
        alert('Add at least one field first')
        return
    }
    if (!state.pdfFile) {
        alert('Upload a PDF first')
        return
    }

    const project = {
        pdf_file: state.pdfFile,
        page_width: state.pageWidth,
        page_height: state.pageHeight,
        dpi: state.dpi || 150,
        fields: state.fields   // includes live sample_text filled by user
    }

    try {
        const res = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(project)
        })
        const data = await res.json()
        if (data.error) { alert(data.error); return }
        window.open(data.url)
    } catch (err) {
        alert('Render failed: ' + err.message)
    }
}


// ─── JSON Export ───────────────────────────────────────────────────────────
async function exportJSON() {
    if (state.fields.length === 0) {
        alert('Add at least one field before exporting')
        return
    }

    const project = {
        pdf_file: state.pdfFile,
        page_width: state.pageWidth,
        page_height: state.pageHeight,
        dpi: state.dpi,
        fields: state.fields
    }

    const blob = new Blob([JSON.stringify(project, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `project_${Date.now()}.json`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
}
