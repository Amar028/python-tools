function renderSidebar() {
    try {
        const list = document.getElementById('fieldList')
        if (!list) return

        if (state.fields.length === 0) {
            list.innerHTML = '<div style="color:var(--text-muted);font-size:11px;text-align:center;padding:30px;background:rgba(0,0,0,0.02);border-radius:12px;border:1px dashed var(--border)">No layers added yet.</div>'
            return
        }

        list.innerHTML = state.fields.map((field, i) => `
            <div class="field-item${field.id === state.selectedId ? ' active' : ''}"
                 onclick="selectField('${field.id}')">
                <span class="field-index">#${i + 1}</span>
                <i class="fas ${field.type === 'image' ? 'fa-image' : 'fa-font'} opacity-50" style="font-size: 10px"></i>
                <span class="field-name">${field.name}</span>
                <button class="btn btn-sm border-0 px-1 text-inherit" 
                        style="color: ${field.id === state.selectedId ? '#fff' : 'var(--accent)'}"
                        onclick="event.stopPropagation();deleteField('${field.id}')" title="Delete">
                    <i class="fas fa-times" style="font-size:11px"></i>
                </button>
            </div>
        `).join('')
    } catch (e) { console.error("Sidebar Error:", e) }
}

function renderProperties() {
    try {
        const panel = document.getElementById('propertiesPanel')
        const field = getSelectedField()

        if (!field) {
            panel.style.display = 'none'
            return
        }

        panel.style.display = 'block'

        // Type and Controls Visibility
        const typeEl = document.getElementById('propType')
        if (typeEl) typeEl.value = field.type
        
        const tc = document.getElementById('textControls')
        if (tc) tc.style.display = field.type === 'text' ? 'block' : 'none'
        
        const ic = document.getElementById('imageControls')
        if (ic) ic.style.display = field.type === 'image' ? 'block' : 'none'

        // Basic Values
        const setVal = (id, val) => { const el = document.getElementById(id); if (el) el.value = val; }
        const setChecked = (id, val) => { const el = document.getElementById(id); if (el) el.checked = val; }

        setVal('propName', field.name)
        setVal('propX', Math.round(field.x))
        setVal('propY', Math.round(field.y))
        setVal('propWidth', Math.round(field.width))
        setVal('propHeight', Math.round(field.height))
        setVal('propBgColor', field.bg_color || '#ffffff')
        setChecked('propUseBg', field.use_bg || false)

        if (field.type === 'text') {
            setVal('propSample', field.sample_text || '')
            setVal('propFontSize', field.font_size)
            setVal('propFontFamily', field.font_family)
            setVal('propColor', field.color)

            // Horizontal alignment
            document.querySelectorAll('.align-btn').forEach(btn => {
                btn.classList.toggle('active', btn.dataset.value === field.text_align)
            })
            // Vertical alignment
            document.querySelectorAll('.v-align-btn').forEach(btn => {
                btn.classList.toggle('active', btn.dataset.value === (field.vertical_align || 'center'))
            })
            // B / I / U
            const bold = document.getElementById('btnBold')
            const italic = document.getElementById('btnItalic')
            const underline = document.getElementById('btnUnderline')
            if (bold) bold.classList.toggle('active', !!field.bold)
            if (italic) italic.classList.toggle('active', !!field.italic)
            if (underline) underline.classList.toggle('active', !!field.underline)
        }
    } catch (e) { console.error("Properties Error:", e) }
}

function updateFieldType(type) {
    const field = getSelectedField()
    if (!field) return
    field.type = type
    if (type === 'image' && field.width < 100) {
        field.width = 150
        field.height = 150
    }
    renderAll()
}

function handleImageFieldUpload(input) {
    const file = input.files[0]
    if (!file) return
    const reader = new FileReader()
    reader.onload = (e) => {
        const field = getSelectedField()
        if (field) {
            field.image_url = e.target.result
            renderAll()
        }
    }
    reader.readAsDataURL(file)
}

function updateSelectedField(key, value) {
    const field = getSelectedField()
    if (!field) return
    field[key] = value
    renderAll()
}

function toggleField(key) {
    const field = getSelectedField()
    if (!field) return
    field[key] = !field[key]
    renderAll()
}

function deleteSelectedField() {
    const field = getSelectedField()
    if (!field) return
    if (confirm('Delete layer "' + field.name + '"?')) {
        deleteField(field.id)
    }
}
