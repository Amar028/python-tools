def spans_to_html(spans):
    blocks = []
    for span in spans:
        blocks.append(f'''
            <div class="editable"
                contenteditable="true"
                style="
                    position:absolute;
                    left:{span['x']}px;
                    top:{span['y']}px;
                    font-size:{span['size']}px;
                    font-family:{span['font']};
                ">
                {span['text']}
            </div>
        ''')
    return f'<div class="certificate-page">{"".join(blocks)}</div>'


def wrap_for_print(html_content):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: 'Segoe UI', Arial, sans-serif; }}
        .certificate-page {{
            position: relative;
            width: 1200px;
            height: 850px;
            overflow: hidden;
            background-size: cover !important;
            background-position: center !important;
            background-repeat: no-repeat !important;
        }}
        .editable {{
            position: absolute;
            min-width: 40px;
            min-height: 20px;
            padding: 2px 4px;
            color: #000;
        }}
    </style>
</head>
<body>
    {html_content}
</body>
</html>'''
