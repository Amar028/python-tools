#!/usr/bin/env python
"""
Test 3-step signing workflow:
1. Stamp on right
2. Sign on first page left + stamp on left
3. Sign on right
"""

import os
import sys
from dsc_signer import sign_pdf, stamp_pdf, load_pkcs11_signer, calculate_signature_box, find_next_signature_position

PKCS11_LIB = r"C:\Windows\System32\Watchdata\PROXKey CSP India V3.0\wdpkcs.dll"
CERT_FILE = "test_cert.pem"
KEY_FILE = "test_key.pem"
INPUT_PDF = "media/test_doc.pdf"
OUTPUT_PDF = "media/test_signed_final2.pdf"

def load_test_signer():
    from pyhanko.sign.signers import SimpleSigner
    return SimpleSigner.load(
        pkcs11_lib=PKCS11_LIB,
        cert_file=CERT_FILE,
        key_file=KEY_FILE,
    )

def main():
    if not os.path.exists(INPUT_PDF):
        print(f"Input PDF not found: {INPUT_PDF}")
        sys.exit(1)

    print("Loading signer...")
    try:
        signer = load_test_signer()
    except Exception as e:
        print(f"Note: PKCS11 load failed (expected without hardware): {e}")
        print("Using test signer for simulation...")
        from pyhanko.sign.signers import SimpleSigner
        signer = SimpleSigner.load(cert_file=CERT_FILE, key_file=KEY_FILE)

    current_pdf = INPUT_PDF

    print("Step 1: Stamp on right (other pages only)...")
    step1 = "media/step1_out.pdf"
    stamp_pdf(current_pdf, step1, signer_name="Test Signer", position="right", margin=50, skip_first=True)
    current_pdf = step1

    print("Step 2: Sign on first page left + stamp on left (other pages)...")
    signer_name = "Test Signer"

    box_left = calculate_signature_box(current_pdf, page_num=1, position='left', box_width=200, box_height=50, margin=50)
    step2 = "media/step2_out.pdf"
    sign_pdf(current_pdf, step2, signer, field_name="Signature_Left", page=1, box=box_left, signer_name=signer_name)
    current_pdf = step2

    step2b = "media/step2_out_stamped.pdf"
    stamp_pdf(current_pdf, step2b, signer_name=signer_name, position="left", margin=50, skip_first=True)
    current_pdf = step2b

    print("Step 3: Sign on right...")
    box_right = calculate_signature_box(current_pdf, page_num=1, position='right', box_width=200, box_height=50, margin=50)
    sign_pdf(current_pdf, OUTPUT_PDF, signer, field_name="Signature_Right", page=1, box=box_right, signer_name=signer_name)

    print(f"Done: {OUTPUT_PDF}")

if __name__ == '__main__':
    main()