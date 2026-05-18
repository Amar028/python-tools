import uuid
import os
from config import GENERATED_FOLDER
from services.html_service import wrap_for_print


def export_html(html_content):
    filename = f'{uuid.uuid4()}.html'
    filepath = os.path.join(GENERATED_FOLDER, filename)

    full_html = wrap_for_print(html_content)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(full_html)

    return filename
