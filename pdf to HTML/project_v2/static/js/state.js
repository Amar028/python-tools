const state = {
    fields: [],
    selectedId: null,
    pageWidth: 800,
    pageHeight: 1100,
    backgroundImage: null,
    pdfFile: null,
    dpi: 150,
    image_url: null,
    mode: 'design'
}

function saveState() {
    if (!state.pdfFile && state.fields.length === 0) return
    const data = {
        fields: state.fields,
        pdfFile: state.pdfFile,
        pageWidth: state.pageWidth,
        pageHeight: state.pageHeight,
        dpi: state.dpi,
        image_url: state.image_url,
        mode: state.mode
    }
    localStorage.setItem('pdf_designer_project', JSON.stringify(data))
}

function loadState() {
    const saved = localStorage.getItem('pdf_designer_project')
    if (!saved) return false
    try {
        const data = JSON.parse(saved)
        Object.assign(state, data)
        return true
    } catch (e) {
        return false
    }
}

function addField(x, y) {
    const nextNum = state.fields.length + 1
    const fieldId = 'f_' + Math.random().toString(36).substr(2, 9)
    
    const field = {
        id: fieldId,
        name: 'Field ' + nextNum,
        x: Math.round(x) || 100,
        y: Math.round(y) || 100,
        width: 300,
        height: 50,
        font_size: 32,
        font_family: 'Arial',
        color: '#000000',
        bg_color: '#ffffff',
        use_bg: false,
        text_align: 'center',
        vertical_align: 'center',
        bold: false,
        italic: false,
        underline: false,
        sample_text: 'Field ' + nextNum,
        type: 'text',
        image_url: null
    }
    
    state.fields.push(field)
    if (typeof selectField === 'function') {
        selectField(fieldId)
    } else {
        state.selectedId = fieldId
    }
    
    if (typeof renderAll === 'function') renderAll()
    return field
}

function deleteField(id) {
    state.fields = state.fields.filter(f => f.id !== id)
    if (state.selectedId === id) {
        state.selectedId = state.fields.length > 0 ? state.fields[state.fields.length - 1].id : null
    }
    if (typeof renderAll === 'function') renderAll()
}

function duplicateField(id) {
    const src = state.fields.find(f => f.id === id)
    if (!src) return
    const nextNum = state.fields.length + 1
    const fieldId = 'f_' + Math.random().toString(36).substr(2, 9)
    
    const field = { 
        ...src, 
        id: fieldId, 
        name: src.name + ' (Copy)', 
        y: src.y + 30, 
        x: src.x + 30 
    }
    state.fields.push(field)
    if (typeof selectField === 'function') selectField(fieldId)
    if (typeof renderAll === 'function') renderAll()
}

function getFieldById(id) {
    return state.fields.find(f => f.id === id)
}

function getSelectedField() {
    return state.fields.find(f => f.id === state.selectedId) || null
}
