#!/usr/bin/env python
"""
DSC Signer Server - Server-side version that accepts PDF bytes instead of file paths
"""

import io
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


def get_page_dimensions(pdf_bytes: bytes, page_num: int = 1):
    reader = PdfFileReader(io.BytesIO(pdf_bytes))
    p = reader.find_page_for_modification(page_num - 1)
    page_obj = p[0].get_object() if hasattr(p[0], 'get_object') else p[0]
    mb = page_obj.get('/MediaBox') or page_obj.get('/CropBox')
    if mb:
        return float(mb[2]) - float(mb[0]), float(mb[3]) - float(mb[1])
    return 612, 792


def get_num_pages(pdf_bytes: bytes) -> int:
    reader = PdfFileReader(io.BytesIO(pdf_bytes))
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


def get_existing_signatures(pdf_bytes: bytes) -> list:
    reader = PdfFileReader(io.BytesIO(pdf_bytes))
    try:
        return list(reader.get_form_as_dict().keys())
    except:
        return []


def calculate_signature_box(pdf_bytes: bytes, page_num: int = 1, position: str = 'right',
                        box_width: float = 200, box_height: float = 40, margin: float = 50):
    width, height = get_page_dimensions(pdf_bytes, page_num)
    if position == 'right':
        x1 = width - box_width - margin
    else:
        x1 = margin
    return (x1, margin, x1 + box_width, margin + box_height)


def find_next_signature_position(pdf_bytes: bytes, page_num: int = 1, box_width: float = 200,
                             box_height: float = 40, margin: float = 50):
    sigs = get_existing_signatures(pdf_bytes)
    has_right = any('Right' in s for s in sigs)
    has_left = any('Left' in s for s in sigs)

    if not has_right:
        return 'Right', calculate_signature_box(pdf_bytes, page_num, 'right', box_width, box_height, margin)
    elif not has_left:
        return 'Left', calculate_signature_box(pdf_bytes, page_num, 'left', box_width, box_height, margin)
    else:
        return f'Sig{len(sigs) + 1}', calculate_signature_box(pdf_bytes, page_num, 'right', box_width, box_height, margin)


def load_pkcs11_signer(pkcs11_lib: str, token_label: str = None, cert_label: str = None,
                    cert_file: str = None, pin: str = None):
    session = pkcs11_mod.open_pkcs11_session(pkcs11_lib, token_label=token_label, user_pin=pin)
    return pkcs11_mod.PKCS11Signer(session, cert_label=cert_label)


def stamp_pdf_bytes(input_pdf_bytes: bytes, signer_name: str = 'DSC',
                    position: str = 'bottom-left', font_size: float = 9, margin: float = 30,
                    skip_first: bool = False) -> bytes:
    """Stamp PDF from bytes and return stamped bytes."""
    import fitz

    doc = fitz.open(stream=input_pdf_bytes, filetype='pdf')
    num_pages = len(doc)

    for i in range(num_pages):
        if skip_first and i == 0:
            continue
        page = doc[i]
        pw = page.rect.width
        ph = page.rect.height
        y = ph - margin - 20
        txt_content = f'Signed by: {signer_name}'
        
        if position in ('left', 'auto'):
            page.insert_text((margin+20, y), txt_content, fontsize=font_size, color=(0,0,0))
        if position in ('right', 'bottom'):
            page.insert_text((pw-margin-140, y), txt_content, fontsize=font_size, color=(0,0,0))

    output_buffer = io.BytesIO()
    doc.save(output_buffer, garbage=0, deflate=False)
    doc.close()
    
    return output_buffer.getvalue()


def sign_pdf_bytes(input_pdf_bytes: bytes, signer, field_name: str = None, page: int = 1,
                   box: tuple = None, signer_name: str = None, reason: str = 'Digitally signed',
                   location: str = 'India', contact: str = None, timestamp_url: str = None) -> bytes:
    """Sign PDF from bytes and return signed bytes."""
    if box is None:
        position, box = find_next_signature_position(input_pdf_bytes, page)
        field_name = field_name or f'Signature_{position}'

    writer = IncrementalPdfFileWriter(io.BytesIO(input_pdf_bytes))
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
    
    output_buffer = io.BytesIO()
    pdf_signer.sign_pdf(writer, output=output_buffer)
    return output_buffer.getvalue()


def sign_pdf_from_bytes(
    pdf_bytes: bytes,
    pkcs11_lib: str = None,
    pin: str = None,
    token_label: str = None,
    cert_label: str = None,
    signer_name: str = None,
    reason: str = 'Digitally signed',
    location: str = 'India',
    page: int = 1,
    signature_slot: str = 'auto',
    margin: float = 50,
    timestamp_url: str = None,
    field_name: str = None,
    stamp_only: bool = False,
    signer=None
) -> bytes:
    """
    Main function to sign PDF from bytes.
    
    Args:
        pdf_bytes: PDF content as bytes
        pkcs11_lib: Path to PKCS#11 library (or None if signer provided)
        pin: Token PIN (or None if signer provided)
        token_label: Token label (optional)
        cert_label: Certificate label (optional)
        signer_name: Signer name to display
        reason: Reason for signing
        location: Location
        page: Page number to sign
        signature_slot: 'auto', 'right', or 'left'
        margin: Margin for signature box
        timestamp_url: Timestamp URL (optional)
        field_name: Custom field name (optional)
        stamp_only: If True, only stamp without digital signature
        signer: Pre-loaded signer (optional, alternative to pkcs11_lib)
    
    Returns:
        Signed PDF as bytes
    """
    if signer is None:
        if pkcs11_lib is None or pin is None:
            raise ValueError("Either signer or pkcs11_lib+pin must be provided")
        signer = load_pkcs11_signer(pkcs11_lib, token_label, cert_label, pin=pin)

    if signature_slot == 'right':
        box = calculate_signature_box(pdf_bytes, page, 'right', margin=margin)
        position = 'Right'
    elif signature_slot == 'left':
        box = calculate_signature_box(pdf_bytes, page, 'left', margin=margin)
        position = 'Left'
    else:
        position, box = find_next_signature_position(pdf_bytes, page, margin=margin)
        field_name = field_name or f'Signature_{position}'

    if stamp_only:
        return stamp_pdf_bytes(pdf_bytes, signer_name or 'DSC', margin=margin)

    signed_bytes = sign_pdf_bytes(
        pdf_bytes, signer, field_name, page, box,
        signer_name, reason, location, timestamp_url=timestamp_url
    )
    return signed_bytes
