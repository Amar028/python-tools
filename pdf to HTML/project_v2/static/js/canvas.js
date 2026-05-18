let zoomLevel = 1
let dragState = null
let fieldElements = {}

/**
 * PRODUCTION GRADE RENDERING - ULTIMATE STABILITY EDITION
 */

function renderAll() {
    try {
        console.log("Full Render Started");
        renderFields()
        if (typeof renderSidebar === 'function') renderSidebar()
        if (typeof renderProperties === 'function') renderProperties()
        if (typeof saveState === 'function') saveState()
    } catch (e) {
        console.error("RenderAll Crash:", e);
    }
}

function renderFields() {
    try {
        const overlay = document.getElementById('fieldsOverlay')
        if (!overlay) return
        
        overlay.innerHTML = ''
        fieldElements = {}

        // Ensure stage has a size
        const stage = document.getElementById('canvasStage')
        if (stage) {
            const w = state.pageWidth || 800
            const h = state.pageHeight || 1100
            stage.style.width = w + 'px'
            stage.style.height = h + 'px'
            stage.style.position = 'relative'
            stage.style.backgroundColor = '#ffffff'
        }

        if (!state.fields) state.fields = []

        state.fields.forEach((field) => {
            const el = buildFieldElement(field)
            if (el) {
                overlay.appendChild(el)
                fieldElements[field.id] = el
            }
        })
    } catch (e) {
        console.error("RenderFields Crash:", e);
    }
}

function buildFieldElement(field) {
    try {
        const el = document.createElement('div')
        el.className = 'field-overlay'
        el.id = 'dom_' + field.id
        
        if (!field.type) field.type = 'text'
        
        // Interaction
        if (state.mode === 'design') {
            el.style.cursor = 'move'
            el.addEventListener('mousedown', (e) => {
                if (e.target.classList.contains('resize-handle')) return
                e.stopPropagation()
                e.preventDefault()
                selectField(field.id)
                startDrag(e, field.id)
            })
        }

        // Contents
        if (field.type === 'image') {
            if (state.mode === 'fill') {
                el.style.cursor = 'pointer'
                el.style.overflow = 'hidden'
                const fileInput = document.createElement('input')
                fileInput.type = 'file'
                fileInput.accept = 'image/*'
                fileInput.style.display = 'none'
                el.appendChild(fileInput)
                fileInput.addEventListener('change', (e) => {
                    const file = e.target.files[0]
                    if (!file) return
                    const reader = new FileReader()
                    reader.onload = (ev) => {
                        field.image_url = ev.target.result
                        if (typeof saveState === 'function') saveState()
                        renderAll()
                    }
                    reader.readAsDataURL(file)
                    e.target.value = ''
                })
                if (field.image_url) {
                    const img = document.createElement('img')
                    img.src = field.image_url
                    img.style.cssText = 'width:100%;height:100%;object-fit:contain;pointer-events:none;display:block;'
                    el.appendChild(img)
                } else {
                    const uploadWrap = document.createElement('div')
                    uploadWrap.style.cssText = 'width:100%;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;pointer-events:none;'
                    uploadWrap.innerHTML = '<i class="fas fa-cloud-upload-alt" style="font-size:26px;opacity:0.35"></i><span style="font-size:11px;font-weight:600;opacity:0.45">Click to upload image</span>'
                    el.appendChild(uploadWrap)
                }
                el.addEventListener('click', () => fileInput.click())
            } else {
                if (field.image_url) {
                    const img = document.createElement('img')
                    img.src = field.image_url
                    img.style.cssText = 'width:100%;height:100%;object-fit:contain;pointer-events:none;'
                    el.appendChild(img)
                } else {
                    const lbl = document.createElement('div')
                    lbl.className = 'field-label'
                    lbl.innerHTML = '<i class="fas fa-image"></i> IMAGE'
                    lbl.style.pointerEvents = 'none'
                    el.appendChild(lbl)
                }
            }
        } else {
            if (state.mode === 'fill') {
                const input = document.createElement('input')
                input.type = 'text'
                input.className = 'field-input'
                input.value = field.sample_text || ''
                input.style.cssText = 'width:100%;height:100%;border:none;background:transparent;text-align:center;outline:none;'
                input.addEventListener('input', (e) => {
                    field.sample_text = e.target.value
                    if (typeof saveState === 'function') saveState()
                })
                el.appendChild(input)
            } else {
                const label = document.createElement('div')
                label.className = 'field-label'
                label.style.pointerEvents = 'none'
                label.textContent = field.sample_text || field.name || 'TEXT FIELD'
                el.appendChild(label)
            }
        }

        if (state.mode === 'design') {
            const handle = document.createElement('div')
            handle.className = 'resize-handle'
            handle.style.cssText = 'position:absolute;bottom:-6px;right:-6px;width:14px;height:14px;background:#ff4757;border:2px solid #fff;border-radius:50%;cursor:nwse-resize;z-index:1000;'
            handle.addEventListener('mousedown', (e) => {
                e.stopPropagation()
                e.preventDefault()
                selectField(field.id)
                startResize(e, field.id)
            })
            el.appendChild(handle)
        }

        applyFieldStyle(el, field)
        return el
    } catch (e) {
        console.error("BuildFieldElement Crash:", e);
        return null
    }
}

function applyFieldStyle(el, field) {
    if (!el || !field) return
    try {
        const isSelected = field.id === state.selectedId
        
        el.style.position = 'absolute'
        el.style.left = (parseFloat(field.x) || 0) + 'px'
        el.style.top = (parseFloat(field.y) || 0) + 'px'
        el.style.width = (parseFloat(field.width) || 300) + 'px'
        el.style.height = (parseFloat(field.height) || 50) + 'px'
        
        el.style.border = isSelected ? '2px solid #ff4757' : '1px solid #4f6ef7'
        el.style.backgroundColor = field.use_bg ? (field.bg_color || '#ffffff') : 'rgba(79, 110, 247, 0.1)'
        el.style.color = field.color || '#000000'
        el.style.fontSize = (field.font_size || 24) + 'px'
        el.style.fontFamily = field.font_family || 'Arial'
        el.style.fontWeight = field.bold ? 'bold' : 'normal'
        el.style.fontStyle = field.italic ? 'italic' : 'normal'
        el.style.textDecoration = field.underline ? 'underline' : 'none'
        el.style.textAlign = field.text_align || 'center'
        el.style.display = 'flex'
        el.style.flexDirection = 'column'
        el.style.alignItems = field.text_align === 'left' ? 'flex-start' : (field.text_align === 'right' ? 'flex-end' : 'center')
        el.style.justifyContent = field.vertical_align || 'center'
        el.style.zIndex = isSelected ? '9999' : '100'
        
        el.classList.toggle('selected', isSelected)
        
        const handle = el.querySelector('.resize-handle')
        if (handle) handle.style.display = isSelected ? 'block' : 'none'
    } catch (e) {
        console.error("ApplyFieldStyle Crash:", e);
    }
}

function selectField(id) {
    try {
        state.selectedId = id
        if (typeof renderSidebar === 'function') renderSidebar()
        if (typeof renderProperties === 'function') renderProperties()
        
        Object.keys(fieldElements).forEach(fid => {
            const f = state.fields.find(f => f.id === fid)
            if (f) applyFieldStyle(fieldElements[fid], f)
        })
    } catch (e) {
        console.error("SelectField Crash:", e);
    }
}

function startDrag(e, fieldId) {
    const field = state.fields.find(f => f.id === fieldId)
    if (!field) return
    dragState = {
        type: 'drag', fieldId, startX: e.clientX, startY: e.clientY,
        origX: parseFloat(field.x) || 0, origY: parseFloat(field.y) || 0
    }
    document.addEventListener('mousemove', onDragMove)
    document.addEventListener('mouseup', onDragEnd)
    document.body.style.cursor = 'move'
}

function startResize(e, fieldId) {
    const field = state.fields.find(f => f.id === fieldId)
    if (!field) return
    dragState = {
        type: 'resize', fieldId, startX: e.clientX, startY: e.clientY,
        origW: parseFloat(field.width) || 300, origH: parseFloat(field.height) || 50
    }
    document.addEventListener('mousemove', onDragMove)
    document.addEventListener('mouseup', onDragEnd)
    document.body.style.cursor = 'nwse-resize'
}

function onDragMove(e) {
    if (!dragState) return
    const field = state.fields.find(f => f.id === dragState.fieldId)
    if (!field) return
    
    const dx = (e.clientX - dragState.startX) / zoomLevel
    const dy = (e.clientY - dragState.startY) / zoomLevel
    
    if (dragState.type === 'drag') {
        field.x = dragState.origX + dx
        field.y = dragState.origY + dy
    } else {
        field.width = Math.max(20, dragState.origW + dx)
        field.height = Math.max(20, dragState.origH + dy)
    }
    
    const el = fieldElements[field.id]
    if (el) applyFieldStyle(el, field)
}

function onDragEnd() {
    dragState = null
    document.removeEventListener('mousemove', onDragMove)
    document.removeEventListener('mouseup', onDragEnd)
    document.body.style.cursor = 'default'
    if (typeof saveState === 'function') saveState()
    if (typeof renderSidebar === 'function') renderSidebar()
}

function zoomIn() { zoomLevel = Math.min(zoomLevel + 0.1, 2); applyZoom() }
function zoomOut() { zoomLevel = Math.max(zoomLevel - 0.1, 0.3); applyZoom() }
function zoomReset() { zoomLevel = 1; applyZoom() }

function applyZoom() {
    const stage = document.getElementById('canvasStage')
    if (stage) stage.style.transform = `scale(${zoomLevel})`
    const lbl = document.getElementById('zoomLabel')
    if (lbl) lbl.textContent = Math.round(zoomLevel * 100) + '%'
}

function addFieldAtCenter() {
    const x = (state.pageWidth || 800) / 2 - 150
    const y = (state.pageHeight || 1100) / 2 - 25
    if (typeof addField === 'function') addField(x, y)
    renderAll()
}

function setBackground(imageUrl, pageWidth, pageHeight) {
    const bg = document.getElementById('bgImage')
    if (bg) {
        bg.src = imageUrl
        bg.style.display = 'block'
    }
    state.pageWidth = pageWidth
    state.pageHeight = pageHeight
    renderAll()
}
