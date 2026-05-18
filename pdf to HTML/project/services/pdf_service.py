import fitz
import uuid
import os
from config import UPLOAD_FOLDER


def save_uploaded_pdf(pdf_file):
    filename = f'{uuid.uuid4()}.pdf'
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    pdf_file.save(filepath)
    return filepath


def extract_text_blocks(filepath):
    doc = fitz.open(filepath)
    page = doc[0]
    blocks = page.get_text('dict')['blocks']

    text_spans = []
    for block in blocks:
        if 'lines' not in block:
            continue
        for line in block['lines']:
            for span in line['spans']:
                text_spans.append({
                    'text': span['text'],
                    'x': span['bbox'][0],
                    'y': span['bbox'][1],
                    'size': span['size'],
                    'font': span.get('font', 'Arial'),
                    'color': span.get('color', '#000000')
                })

    doc.close()
    return text_spans
