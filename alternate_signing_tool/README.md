# DSC Signer - Digital Signature Certificate Signing Tool

A web-based tool for digitally signing PDF documents using PKCS#11 tokens (eToken, nPro, nForce, etc.)

## Requirements

- Python 3.10+
- pyHanko with PKCS11 support
- Flask

## Installation

```bash
pip install -r requirements.txt
```

## Usage

1. **Start the web server:**
   ```bash
   python app.py
   ```

2. **Open in browser:**
   ```
   http://127.0.0.1:55001
   ```

## Options

- **Token Brand**: Select your token brand (eToken, nPro, nForce, Gemalto, WatchData)
- **PKCS#11 Library**: Select the DLL file (auto-detected or enter custom path)
- **Token Label**: Token name (optional)
- **Certificate Label**: Certificate name (optional)
- **Signer Name**: Name to display in signature
- **Signature Position**: Right, Left, or Auto (right first, then left)
- **Action**: 
  - Only Sign - Sign the document
  - Stamp + Sign - Stamp every page, then sign
  - Only Stamp - Add stamp without signing

## Running in Production

For production deployment, run with:
```bash
python app.py
# or with gunicorn:
pip install gunicorn
gunicorn -w 4 app:app
```

## Features

- Automatic signature placement (right → left → right → ...)
- Stamping every page with signer name before signing
- Multiple token brand support with auto-detection
- Custom PKCS#11 library path
- Configurable signature box size and margin

## Important Notes

- Stamping BEFORE signing ensures signature validity
- Stamping AFTER signing will invalidate the existing signature
- The tool uses incremental updates to preserve document integrity