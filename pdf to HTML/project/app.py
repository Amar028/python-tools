from flask import Flask, render_template, request, jsonify, send_from_directory
from config import GENERATED_FOLDER
from services.pdf_service import save_uploaded_pdf, extract_text_blocks
from services.html_service import spans_to_html
from services.export_service import export_html

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_pdf():
    if 'pdf' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    filepath = save_uploaded_pdf(request.files['pdf'])
    spans = extract_text_blocks(filepath)
    html = spans_to_html(spans)

    return jsonify({'html': html})


@app.route('/export', methods=['POST'])
def export():
    data = request.json
    html = data.get('html', '')
    filename = export_html(html)

    return jsonify({
        'message': 'Export ready',
        'file': filename,
        'url': f'/download/{filename}'
    })


@app.route('/download/<filename>')
def download(filename):
    return send_from_directory(GENERATED_FOLDER, filename)


if __name__ == '__main__':
    app.run(debug=True)
