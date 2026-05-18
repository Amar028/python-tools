#!/usr/bin/env python
"""
Test server-side signing with bytes-based input/output
"""

import os
import sys
from dsc_signer_server import (
    sign_pdf_from_bytes,
    stamp_pdf_bytes,
    get_num_pages,
    get_page_dimensions,
    calculate_signature_box,
    find_next_signature_position,
)

CERT_FILE = "test_cert.pem"
KEY_FILE = "test_key.pem"
INPUT_PDF = "media/test_doc.pdf"
OUTPUT_PDF = "media/test_server_signed.pdf"


def load_test_signer():
    from pyhanko.sign.signers import SimpleSigner
    return SimpleSigner.load(cert_file=CERT_FILE, key_file=KEY_FILE)


def main():
    if not os.path.exists(INPUT_PDF):
        print(f"Input PDF not found: {INPUT_PDF}")
        sys.exit(1)

    print("Loading PDF as bytes...")
    with open(INPUT_PDF, 'rb') as f:
        pdf_bytes = f.read()

    print(f"PDF loaded: {len(pdf_bytes)} bytes")
    print(f"Pages: {get_num_pages(pdf_bytes)}")
    w, h = get_page_dimensions(pdf_bytes)
    print(f"Page dimensions: {w} x {h}")

    print("\nSimulating stamp only...")
    stamped_bytes = stamp_pdf_bytes(pdf_bytes, signer_name="Test Signer", margin=50)
    print(f"Stamped: {len(stamped_bytes)} bytes")

    print("\nLoading test signer...")
    signer = load_test_signer()
    print(f"Signer loaded: {signer}")

    position, box = find_next_signature_position(stamped_bytes, page_num=1, margin=50)
    print(f"Signature position: {position}, box: {box}")

    print("\nSigning PDF (bytes-based)...")
    signed_bytes = sign_pdf_from_bytes(
        pdf_bytes=stamped_bytes,
        signer=signer,
        signer_name="Test Signer",
        reason="Test signing",
        location="India",
        page=1,
        signature_slot='auto',
        margin=50,
    )

    print(f"Signed: {len(signed_bytes)} bytes")

    print("\nSaving output...")
    with open(OUTPUT_PDF, 'wb') as f:
        f.write(signed_bytes)

    print(f"Done: {OUTPUT_PDF}")


if __name__ == '__main__':
    main()