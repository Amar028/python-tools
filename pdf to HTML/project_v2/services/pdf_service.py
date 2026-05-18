import fitz
import uuid
import os
from config import UPLOAD_FOLDER


def upload_pdf(pdf_file):
    filename = f'{uuid.uuid4()}.pdf'
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    pdf_file.save(filepath)
    return filepath


def get_page_image(filepath, dpi=150):
    doc = fitz.open(filepath)
    page = doc[0]
    rect = page.rect
    mat = fitz.Matrix(dpi / 72, dpi / 72)
    pix = page.get_pixmap(matrix=mat)

    img_name = os.path.splitext(os.path.basename(filepath))[0] + '.png'
    img_path = os.path.join(UPLOAD_FOLDER, img_name)
    pix.save(img_path)

    doc.close()

    return {
        'image_url': f'/uploads/{img_name}',
        'width': rect.width,
        'height': rect.height,
        'dpi': dpi
    }
