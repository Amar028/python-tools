let editor

require.config({
    paths: {
        vs: 'https://cdn.jsdelivr.net/npm/monaco-editor@0.52.2/min/vs'
    }
})

require(['vs/editor/editor.main'], function () {

    editor = monaco.editor.create(document.getElementById('editor'), {
        value: DEFAULT_HTML,
        language: 'html',
        theme: 'vs-dark',
        automaticLayout: true,
        minimap: { enabled: false },
        scrollBeyondLastLine: false,
        wordWrap: 'on'
    })

    editor.onDidChangeModelContent(() => {
        refreshPreview()
    })

    refreshPreview()
})

function getEditorContent() {
    return editor.getValue()
}

function setEditorContent(html) {
    editor.setValue(html)
    refreshPreview()
}

function insertPlaceholder(text) {
    const selection = editor.getSelection()
    editor.executeEdits('', [{
        range: selection,
        text: text,
        forceMoveMarkers: true
    }])
    refreshPreview()
}

const DEFAULT_HTML = `
<div class="certificate-page"
     style="
        background:linear-gradient(135deg,#ffffff,#eef4ff);
        border:12px solid #1e3a8a;
        border-radius:12px;
     ">

    <img
        src="https://images.unsplash.com/photo-1523050854058-8df90110c9f1?q=80&w=1200&auto=format&fit=crop"
        style="position:absolute; inset:0; width:100%; height:100%; object-fit:cover; opacity:0.12;"
    >

    <div class="editable" contenteditable="true"
         style="top:90px; left:250px; font-size:52px; font-weight:bold; color:#1e3a8a; letter-spacing:3px;">
        CERTIFICATE OF TRAINING
    </div>

    <div class="editable" contenteditable="true"
         style="top:200px; left:430px; font-size:22px; color:#444;">
        This certifies that
    </div>

    <div class="editable" contenteditable="true"
         style="top:280px; left:300px; font-size:48px; font-weight:bold; color:#000; border-bottom:3px solid #1e3a8a; padding-bottom:10px; min-width:600px; text-align:center;">
        {{ trainee_name }}
    </div>

    <div class="editable" contenteditable="true"
         style="top:420px; left:240px; width:720px; text-align:center; font-size:28px; line-height:1.7; color:#333;">
        has successfully completed <b>{{ course_name }}</b>
    </div>

    <div class="editable" contenteditable="true"
         style="top:580px; left:430px; font-size:20px; color:#555;">
        Issued on {{ issue_date }}
    </div>

</div>`
