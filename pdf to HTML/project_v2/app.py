import os
import json
from flask import Flask, render_template, request, jsonify, send_from_directory
from config import UPLOAD_FOLDER, GENERATED_FOLDER, PROJECTS_FOLDER
from services.pdf_service import upload_pdf, get_page_image
from services.project_service import create_field, export_project
from services.render_service import render_fillable_pdf, render_static_pdf

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload-pdf', methods=['POST'])
def upload():
    if 'pdf' not in request.files:
        return jsonify({'error': 'No file'}), 400
    filepath = upload_pdf(request.files['pdf'])
    result = get_page_image(filepath)
    result['pdf_file'] = os.path.basename(filepath)
    return jsonify(result)


@app.route('/field/new', methods=['POST'])
def field_new():
    data = request.json
    field = create_field(data.get('x', 100), data.get('y', 100))
    return jsonify(field)


@app.route('/render-pdf', methods=['POST'])
def render():
    data = request.json
    filename = render_fillable_pdf(data)
    if not filename:
        return jsonify({'error': 'Render failed'}), 400
    return jsonify({'file': filename, 'url': f'/download/{filename}'})


@app.route('/render-final', methods=['POST'])
def render_final():
    data = request.json
    filename = render_static_pdf(data)
    if not filename:
        return jsonify({'error': 'Render failed'}), 400
    return jsonify({'file': filename, 'url': f'/download/{filename}'})


@app.route('/export', methods=['POST'])
def export():
    data = request.json
    filename = export_project(data)
    return jsonify({
        'file': filename,
        'url': f'/download/{filename}'
    })


@app.route('/save-template', methods=['POST'])
def save_template():
    data = request.json
    name = data.get('template_name', 'Untitled').replace(' ', '_')
    filename = f"{name}.json"
    filepath = os.path.join(PROJECTS_FOLDER, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    return jsonify({'message': 'Template saved', 'id': name})


@app.route('/list-templates')
def list_templates():
    files = [f.replace('.json', '') for f in os.listdir(PROJECTS_FOLDER) if f.endswith('.json')]
    return jsonify({'templates': files})


@app.route('/get-template/<name>')
def get_template(name):
    filepath = os.path.join(PROJECTS_FOLDER, f"{name}.json")
    if not os.path.exists(filepath):
        return jsonify({'error': 'Template not found'}), 404
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return jsonify(data)


@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


@app.route('/page-preview/<filename>')
def page_preview(filename):
    """Render page 1 of a PDF as PNG and redirect to the image.
    Used as a fallback for templates saved without image_url."""
    from services.pdf_service import get_page_image
    pdf_path = os.path.join(UPLOAD_FOLDER, filename)
    if not os.path.exists(pdf_path):
        return jsonify({'error': 'PDF not found'}), 404
    result = get_page_image(pdf_path)
    return send_from_directory(UPLOAD_FOLDER, os.path.basename(result['image_url']))


@app.route('/download/<filename>')
def download(filename):
    return send_from_directory(GENERATED_FOLDER, filename)


if __name__ == '__main__':
    app.run(debug=True, port=5001)
