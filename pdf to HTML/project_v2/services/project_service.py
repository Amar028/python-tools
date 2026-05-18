import json
import uuid
import os
from config import GENERATED_FOLDER

FIELD_TEMPLATE = {
    'id': '',
    'name': '',
    'x': 100,
    'y': 100,
    'width': 300,
    'height': 50,
    'font_size': 32,
    'font_family': 'Arial',
    'color': '#000000',
    'text_align': 'center',
    'bold': False,
    'italic': False,
    'sample_text': 'Field'
}


def create_field(x, y):
    field = FIELD_TEMPLATE.copy()
    field['id'] = f'field_{uuid.uuid4().hex[:6]}'
    field['name'] = f'Field'
    field['x'] = round(x, 1)
    field['y'] = round(y, 1)
    return field


def export_project(project):
    filename = f'project_{uuid.uuid4().hex[:8]}.json'
    filepath = os.path.join(GENERATED_FOLDER, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(project, f, indent=2)
    return filename
