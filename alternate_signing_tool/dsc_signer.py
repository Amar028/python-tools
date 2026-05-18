#!/usr/bin/env python
"""
DSC Signer - Digital Signature Certificate signing tool using pyHanko
"""

import argparse
import os
import sys

from pyhanko.sign import signers
from pyhanko.sign.fields import SigFieldSpec
from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.pdf_utils.reader import PdfFileReader
from pyhanko import stamp
from pyhanko.pdf_utils import text as txt
from pyhanko.sign import pkcs11 as pkcs11_mod
from datetime import datetime, timezone, timedelta

def ist_now():
    return datetime.now(timezone(timedelta(hours=5, minutes=30)))


def get_page_dimensions(pdf_path: str, page_num: int = 1):
    with open(pdf_path, 'rb') as f:
        reader = PdfFileReader(f)
        p = reader.find_page_for_modification(page_num - 1)
        page_obj = p[0].get_object() if hasattr(p[0], 'get_object') else p[0]
        mb = page_obj.get('/MediaBox') or page_obj.get('/CropBox')
        if mb:
            return float(mb[2]) - float(mb[0]), float(mb[3]) - float(mb[1])
        return 612, 792


def get_num_pages(pdf_path: str) -> int:
    with open(pdf_path, 'rb') as f:
        reader = PdfFileReader(f)
        try:
            return reader._xrefs.num_infos
        except:
            cnt = 0
            try:
                while True:
                    reader.find_page_for_modification(cnt)
                    cnt += 1
            except:
                pass
            return cnt


def get_existing_signatures(pdf_path: str) -> list:
    with open(pdf_path, 'rb') as f:
        reader = PdfFileReader(f)
        try:
            return list(reader.get_form_as_dict().keys())
        except:
            return []


def calculate_signature_box(pdf_path: str, page_num: int = 1, position: str = 'right',
                        box_width: float = 200, box_height: float = 40, margin: float = 50):
    width, height = get_page_dimensions(pdf_path, page_num)
    if position == 'right':
        x1 = width - box_width - margin
    else:
        x1 = margin
    return (x1, margin, x1 + box_width, margin + box_height)


def find_next_signature_position(pdf_path: str, page_num: int = 1, box_width: float = 200,
                             box_height: float = 40, margin: float = 50):
    sigs = get_existing_signatures(pdf_path)
    has_right = any('Right' in s for s in sigs)
    has_left = any('Left' in s for s in sigs)

    if not has_right:
        return 'Right', calculate_signature_box(pdf_path, page_num, 'right', box_width, box_height, margin)
    elif not has_left:
        return 'Left', calculate_signature_box(pdf_path, page_num, 'left', box_width, box_height, margin)
    else:
        return f'Sig{len(sigs) + 1}', calculate_signature_box(pdf_path, page_num, 'right', box_width, box_height, margin)


def load_pkcs11_signer(pkcs11_lib: str, token_label: str = None, cert_label: str = None,
                    cert_file: str = None, pin: str = None):
    session = pkcs11_mod.open_pkcs11_session(pkcs11_lib, token_label=token_label, user_pin=pin)
    return pkcs11_mod.PKCS11Signer(session, cert_label=cert_label)


def stamp_pdf(input_pdf: str, output_pdf: str, signer_name: str = 'DSC',
            position: str = 'bottom-left', font_size: float = 9, margin: float = 30,
            skip_first: bool = False):
    """Stamp using pymupdf - with full save to avoid reading issues."""
    import fitz
    import os
    import tempfile
    import shutil
    
    fd, temp = tempfile.mkstemp(suffix='.pdf')
    os.close(fd)
    shutil.copy(input_pdf, temp)
    
    doc = fitz.open(temp)
    num_pages = len(doc)

    for i in range(num_pages):
        if skip_first and i == 0:
            continue
        page = doc[i]
        pw = page.rect.width
        ph = page.rect.height
        y = ph - margin - 20
        txt = f'Signed by: {signer_name}'
        
        if position in ('left', 'auto'):
            page.insert_text((margin+20, y), txt, fontsize=font_size, color=(0,0,0))
        if position in ('right', 'bottom'):
            page.insert_text((pw-margin-140, y), txt, fontsize=font_size, color=(0,0,0))

    doc.save(output_pdf, garbage=0, deflate=False)
    doc.close()
    
    try:
        os.unlink(temp)
    except:
        pass
    
    return output_pdf


def sign_pdf(input_pdf: str, output_pdf: str, signer, field_name: str = None, page: int = 1,
           box: tuple = None, signer_name: str = None, reason: str = 'Digitally signed',
           location: str = 'India', contact: str = None, timestamp_url: str = None):
    if box is None:
        position, box = find_next_signature_position(input_pdf, page)
        field_name = field_name or f'Signature_{position}'

    with open(input_pdf, 'rb') as doc:
        writer = IncrementalPdfFileWriter(doc)
        meta = signers.PdfSignatureMetadata(
            field_name=field_name, reason=reason, location=location, contact_info=contact,
            name=signer_name, md_algorithm='sha256',
        )
        pdf_signer = signers.PdfSigner(
            signature_meta=meta, signer=signer,
            new_field_spec=SigFieldSpec(field_name, on_page=page-1, box=box),
            stamp_style=stamp.TextStampStyle(
                stamp_text=f'Signed by: {signer_name or "DSC"}\nSigned on: %(ts)s',
                text_box_style=txt.TextBoxStyle(font_size=10),
                timestamp_format='%d-%m-%Y',
            ),
        )
        if timestamp_url:
            from pyhanko.sign.general import TimeStamper
            pdf_signer.time_stamper = TimeStamper(timestamp_url)
        with open(output_pdf, 'wb') as out:
            pdf_signer.sign_pdf(writer, output=out)
    return field_name


def main():
    parser = argparse.ArgumentParser(description='Sign PDF using DSC')
    parser.add_argument('--pkcs11-lib', '-l', required=True, help='PKCS#11 library path')
    parser.add_argument('--token-label', '-t', default=None, help='Token label')
    parser.add_argument('--cert-label', '-c', default=None, help='Certificate label')
    parser.add_argument('--pin', '-p', required=True, help='Token PIN')
    parser.add_argument('--input', '-i', required=True, help='Input PDF')
    parser.add_argument('--output', '-o', required=True, help='Output PDF')
    parser.add_argument('--field-name', default=None, help='Signature field name')
    parser.add_argument('--page', type=int, default=1, help='Page number')
    parser.add_argument('--signer-name', default=None, help='Signer name')
    parser.add_argument('--signature-slot', default='auto', choices=['auto', 'right', 'left'])
    parser.add_argument('--reason', default='Digitally signed', help='Reason')
    parser.add_argument('--location', default='India', help='Location')
    parser.add_argument('--margin', type=float, default=50, help='Margin')
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f'Error: Input file not found', file=sys.stderr)
        sys.exit(1)

    try:
        signer = load_pkcs11_signer(args.pkcs11_lib, args.token_label, args.cert_label, pin=args.pin)

        if args.signature_slot == 'right':
            box = calculate_signature_box(args.input, args.page, 'right', margin=args.margin)
            position = 'Right'
        elif args.signature_slot == 'left':
            box = calculate_signature_box(args.input, args.page, 'left', margin=args.margin)
            position = 'Left'
        else:
            position, box = find_next_signature_position(args.input, args.page, margin=args.margin)
            args.field_name = args.field_name or f'Signature_{position}'

        sign_pdf(args.input, args.output, signer, args.field_name, args.page, box,
                args.signer_name, args.reason, args.location)
        print(f'Signed: {args.output}')
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()