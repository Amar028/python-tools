#!/usr/bin/env python
"""
DSC Signer Web UI - Flask web interface for Digital Signature Certificate signing
"""

import os
import tempfile
import webbrowser
from threading import Timer
from flask import Flask, render_template, request, send_file, flash, redirect, url_for


def open_browser():
    webbrowser.open('http://127.0.0.1:55001')

app = Flask(__name__)
app.secret_key = 'dsc-signer-secret-key-change-in-production'

COMMON_PKCS11_DLLS = {
    'eToken': [
        r'C:\Windows\System32\eToken.dll',
        r'C:\Windows\SysWOW64\eToken.dll',
        r'C:\Windows\System32\dkck201.dll',
        r'C:\Windows\System32\dkck232.dll',
        r'C:\Windows\System32\etpkcs11.dll',
        r'C:\Windows\System32\gidphp.dll',
        r'C:\Program Files\SafeNet Authentication\SAC\eToken.dll',
        r'C:\Program Files\Gemalto\IDGo 800 PKCS#11\IDP11.dll',
    ],
    'nPro': [
        r'C:\Windows\System32\ngtinkgp.dll',
        r'C:\Program Files\Pro ngPro3\nProGC.dll',
    ],
    'nForce': [
        r'C:\Windows\System32\nfpgpcd.dll',
        r'C:\Windows\System32\CryptoIDA_pkcs11.dll',
        r'C:\Windows\System32\ngp11.dll',
        r'C:\Windows\System32\ngp11v2.dll',
        r'C:\Windows\System32\ngp11v211.dll',
        r'C:\Windows\System32\mtokenpkcs11.dll',
        r'C:\Program Files\nForce\nfpkcs.dll',
    ],
    'WatchData': [
        r'C:\Windows\System32\wdpkcs.dll',
        r'C:\Windows\System32\Watchdata\PROXKey CSP India V3.0\WDPKCS.dll',
        r'C:\Windows\System32\Watchdata\PROXKey CSP India V3.0\wdpkcs.dll',
        r'C:\Program Files\WatchData\WatchData Premium CSP\wdpkcs.dll',
    ],
    'hyperpki': [
        r'C:\Windows\System32\eps2003csp11v2.dll',
    ],
    'epass': [
        r'C:\Windows\System32\eps2003csp11.dll',
    ],
    'Other': [],
}

DEFAULT_DLL = {
    'eToken': r'C:\Windows\System32\eToken.dll',
    'nPro': r'C:\Windows\System32\ngtinkgp.dll',
    'nForce': r'C:\Windows\System32\nfpgpcd.dll',
    'WatchData': r'C:\Windows\System32\wdpkcs.dll',
    'hyperpki': r'C:\Windows\System32\eps2003csp11v2.dll',
    'epass': r'C:\Windows\System32\eps2003csp11.dll',
}


def find_available_dll(brand_dlls):
    """Find first available DLL from list."""
    for dll in brand_dlls:
        if os.path.exists(dll):
            return dll
    return brand_dlls[0] if brand_dlls else ''


@app.route('/')
def index():
    brand = request.args.get('brand', 'WatchData')
    selected_dlls = COMMON_PKCS11_DLLS.get(brand, COMMON_PKCS11_DLLS['Other'])
    default_dll = find_available_dll(selected_dlls)

    return render_template(
        'index.html',
        brands=list(COMMON_PKCS11_DLLS.keys()),
        brand=brand,
        dlls=selected_dlls,
        default_dll=default_dll,
    )


@app.route('/sign', methods=['POST'])
def sign():
    from dsc_signer import sign_pdf, stamp_pdf, load_pkcs11_signer, find_next_signature_position, calculate_signature_box

    brand = request.form.get('brand', 'eToken')
    pkcs11_lib = request.form.get('pkcs11_lib', '')
    pkcs11_lib_custom = request.form.get('pkcs11_lib_custom', '').strip()
    token_label = request.form.get('token_label', '')
    cert_label = request.form.get('cert_label', '')
    pin = request.form.get('pin', '')
    signer_name = request.form.get('signer_name', '')
    signature_slot = request.form.get('signature_slot', 'auto')
    action = request.form.get('action', 'sign')
    box_width = float(request.form.get('box_width', 200))
    box_height = float(request.form.get('box_height', 40))
    margin = float(request.form.get('margin', 50))

    if pkcs11_lib_custom:
        pkcs11_lib = pkcs11_lib_custom

    if 'file' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('index'))

    file = request.files['file']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('index'))

    do_stamp = action in ('both', 'stamp')
    do_sign = action == 'sign' or action == 'both'

    if (do_sign or do_stamp) and (not pkcs11_lib or pkcs11_lib.strip() == ''):
        flash('PKCS#11 library required to get signer name', 'error')
        return redirect(url_for('index'))

    if pkcs11_lib and not os.path.exists(pkcs11_lib):
        flash(f'PKCS#11 library not found: {pkcs11_lib}', 'error')
        return redirect(url_for('index'))

    try:
        input_fd, input_path = tempfile.mkstemp(suffix='.pdf')
        output_fd, output_path = tempfile.mkstemp(suffix='.pdf')
        file.save(input_path)
        os.close(input_fd)
        os.close(output_fd)

        current_pdf = input_path

        if do_stamp:
            stamped_path = output_path.replace('.pdf', '_stamped.pdf')
            stamp_position = signature_slot if signature_slot != 'auto' else 'right'

            stamp_pdf(
                input_pdf=current_pdf,
                output_pdf=stamped_path,
                signer_name=signer_name or 'DSC',
                skip_first=True,
                position=stamp_position,
            )

            current_pdf = stamped_path
            if not do_sign:
                safe_name = os.path.basename(file.filename)
                try:
                    os.unlink(input_path)
                except:
                    pass
                return send_file(
                    stamped_path,
                    as_attachment=True,
                    download_name=f'stamped_{safe_name}',
                    mimetype='application/pdf'
                )
            current_pdf = stamped_path

        if do_sign:
            signer = load_pkcs11_signer(
                pkcs11_lib=pkcs11_lib,
                token_label=token_label or None,
                cert_label=cert_label or None,
                pin=pin or None,
            )

            # Auto-detect signer name from token certificate
            if not signer_name:
                # Try to get from existing signature on document
                from pyhanko.pdf_utils.reader import PdfFileReader
                try:
                    with open(input_path, 'rb') as f:
                        reader = PdfFileReader(f)
                        sigs = reader.embedded_signatures
                        for sig in sigs:
                            try:
                                signer_name = sig.signer_certificate.subject.get_attributes_for_oid(
                                    cryptography.x509.oid.NameOID.COMMON_NAME
                                )[0].value
                                break
                            except:
                                pass
                except:
                    pass
                
                # Try from token if no signature found
                if not signer_name:
                    try:
                        signing_cert = signer.signing_cert
                        if signing_cert:
                            from cryptography.x509.oid import NameOID
                            for attr in signing_cert.subject:
                                if attr.oid == NameOID.COMMON_NAME:
                                    signer_name = attr.value
                                    break
                    except:
                        pass

            if signature_slot == 'auto':
                position, box = find_next_signature_position(
                    current_pdf, page_num=1,
                    box_width=box_width, box_height=box_height, margin=margin
                )
            elif signature_slot == 'right':
                box = calculate_signature_box(
                    current_pdf, page_num=1, position='right',
                    box_width=box_width, box_height=box_height, margin=margin
                )
                position = 'Right'
            elif signature_slot == 'left':
                box = calculate_signature_box(
                    current_pdf, page_num=1, position='left',
                    box_width=box_width, box_height=box_height, margin=margin
                )
                position = 'Left'
            else:
                box = None
                position = 'Auto'

            sign_pdf(
                input_pdf=current_pdf,
                output_pdf=output_path,
                signer=signer,
                field_name=f'Signature_{position}',
                page=1,
                box=box,
                signer_name=signer_name or 'DSC',
            )

        safe_name = os.path.basename(file.filename)
        result = send_file(
            output_path,
            as_attachment=True,
            download_name=f'signed_{safe_name}',
            mimetype='application/pdf'
        )

        try:
            os.unlink(input_path)
        except:
            pass
        try:
            os.unlink(output_path)
        except:
            pass
        try:
            if do_stamp and current_pdf != input_path:
                os.unlink(current_pdf)
        except:
            pass

        return result

    except Exception as e:
        flash(f'Error: {str(e)}', 'error')
        return redirect(url_for('index'))


if __name__ == '__main__':
    Timer(1, open_browser).start()
    app.run(debug=True, host='127.0.0.1', port=55001)