import fitz
import uuid
import os
import base64
import io
from config import UPLOAD_FOLDER, GENERATED_FOLDER

FONT_MAP = {
    'Arial': 'helv', 'Helvetica': 'helv', 'Times New Roman': 'tiro',
    'Times': 'tiro', 'Georgia': 'tiro', 'Courier New': 'cour',
    'Courier': 'cour', 'Verdana': 'helv'
}

STATIC_FONT_MAP = {
    'Arial': 'helv', 'Helvetica': 'helv', 'Times New Roman': 'times-roman',
    'Georgia': 'times-roman', 'Courier New': 'courier', 'Verdana': 'helv'
}

def render_fillable_pdf(project):
    doc, page, scale = _prepare_doc(project)
    if not doc: return None

    for field in project.get('fields', []):
        x, y, w, h = _get_scaled_coords(field, scale)
        rect = fitz.Rect(x, y, x + w, y + h)
        
        if field.get('use_bg'):
            bg_color = hex_to_rgb(field.get('bg_color', '#ffffff'))
            page.draw_rect(rect, color=None, fill=bg_color)

        if field.get('type') == 'image':
            _insert_image_to_page(page, field, rect)
        else:
            r, g, b = hex_to_rgb(field.get('color', '#000000'))
            fontname = resolve_font(field.get('font_family', 'Arial'), field.get('bold', False), field.get('italic', False))
            
            widget = fitz.Widget()
            widget.rect = rect
            widget.field_type = fitz.PDF_WIDGET_TYPE_TEXT
            widget.field_name = field.get('name', 'field')
            widget.field_value = field.get('sample_text', '')
            widget.text_font = fontname
            widget.text_fontsize = field.get('font_size', 32) * scale
            widget.text_color = (r, g, b)
            widget.border_width = 0.5
            page.add_widget(widget)

            if field.get('underline') and field.get('sample_text', '').strip():
                font_size = field.get('font_size', 32) * scale
                text_y = rect.y1 - 2 * scale
                page.draw_line(
                    fitz.Point(rect.x0, text_y),
                    fitz.Point(rect.x1, text_y),
                    color=(r, g, b),
                    width=max(0.5, font_size * 0.05)
                )

    filename = f'fillable_{uuid.uuid4().hex[:8]}.pdf'
    return _save_doc(doc, filename)

def render_static_pdf(project):
    doc, page, scale = _prepare_doc(project)
    if not doc: return None

    for field in project.get('fields', []):
        x, y, w, h = _get_scaled_coords(field, scale)
        rect = fitz.Rect(x, y, x + w, y + h)
        
        if field.get('use_bg'):
            bg_color = hex_to_rgb(field.get('bg_color', '#ffffff'))
            page.draw_rect(rect, color=None, fill=bg_color)

        if field.get('type') == 'image':
            _insert_image_to_page(page, field, rect)
        else:
            r, g, b = hex_to_rgb(field.get('color', '#000000'))
            font_size = field.get('font_size', 32) * scale
            font_family = field.get('font_family', 'Arial')
            is_bold = field.get('bold', False)
            is_italic = field.get('italic', False)
            is_underline = field.get('underline', False)
            align = {'left': 0, 'center': 1, 'right': 2}.get(field.get('text_align', 'center'), 1)
            fontname = resolve_static_font(font_family, is_bold, is_italic)

            remaining = page.insert_textbox(
                rect,
                field.get('sample_text', ''),
                fontsize=font_size,
                fontname=fontname,
                color=(r, g, b),
                align=align
            )

            if remaining < 0:
                needed_h = h + abs(remaining)
                ratio = max(0.5, h / needed_h * 0.95)
                font_size *= ratio
                page.insert_textbox(
                    rect,
                    field.get('sample_text', ''),
                    fontsize=font_size,
                    fontname=fontname,
                    color=(r, g, b),
                    align=align
                )

            if is_underline and field.get('sample_text', '').strip():
                text_y = rect.y1 - 2 * scale
                page.draw_line(
                    fitz.Point(rect.x0, text_y),
                    fitz.Point(rect.x1, text_y),
                    color=(r, g, b),
                    width=max(0.5, font_size * 0.05)
                )

    filename = f'final_{uuid.uuid4().hex[:8]}.pdf'
    return _save_doc(doc, filename)

def _insert_image_to_page(page, field, rect):
    img_data = field.get('image_url')
    if not img_data or not img_data.startswith('data:image'): return
    
    try:
        header, encoded = img_data.split(",", 1)
        data = base64.b64decode(encoded)
        img_stream = io.BytesIO(data)
        page.insert_image(rect, stream=img_stream, keep_proportion=True)
    except Exception as e:
        print(f"Image insertion error: {e}")

def _prepare_doc(project):
    pdf_file = project.get('pdf_file')
    if not pdf_file: return None, None, None
    src_path = os.path.join(UPLOAD_FOLDER, pdf_file)
    if not os.path.exists(src_path): return None, None, None
    doc = fitz.open(src_path)
    return doc, doc[0], 72 / project.get('dpi', 150)

def _get_scaled_coords(field, scale):
    return (field.get('x', 0) * scale, field.get('y', 0) * scale, 
            field.get('width', 300) * scale, field.get('height', 50) * scale)

def _save_doc(doc, filename):
    out_path = os.path.join(GENERATED_FOLDER, filename)
    doc.save(out_path, garbage=4, deflate=True)
    doc.close()
    return filename

def resolve_font(family, bold, italic):
    base = FONT_MAP.get(family, 'helv')
    variants = {
        'helv': ('Helv', 'HeBo', 'HeIT', 'HeBI'),
        'tiro': ('TiRo', 'TiBo', 'TiIT', 'TiBI'),
        'cour': ('Cour', 'CoBo', 'CoIT', 'CoBI'),
    }
    regular, bold_f, italic_f, bold_italic = variants.get(base, variants['helv'])
    if italic and bold: return bold_italic
    if italic: return italic_f
    if bold: return bold_f
    return regular


def resolve_static_font(family, bold, italic):
    base = STATIC_FONT_MAP.get(family, 'helv')
    variants = {
        'helv': ('Helvetica', 'Helvetica-Bold', 'Helvetica-Oblique', 'Helvetica-BoldOblique'),
        'times-roman': ('Times-Roman', 'Times-Bold', 'Times-Italic', 'Times-BoldItalic'),
        'courier': ('Courier', 'Courier-Bold', 'Courier-Oblique', 'Courier-BoldOblique'),
    }
    regular, bold_f, italic_f, bold_italic = variants.get(base, variants['helv'])
    if italic and bold: return bold_italic
    if italic: return italic_f
    if bold: return bold_f
    return regular

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return (int(hex_color[0:2], 16)/255, int(hex_color[2:4], 16)/255, int(hex_color[4:6], 16)/255)
