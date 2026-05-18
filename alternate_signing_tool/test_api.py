import io
import os
import sys
import time
import subprocess
from reportlab.pdfgen import canvas
from PIL import Image

# Start server in background
server = subprocess.Popen([sys.executable, 'app.py'], 
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)

time.sleep(4)

# Create test PDF
c = canvas.Canvas(io.BytesIO())
c.drawString(100, 750, 'Test Doc')
c.showPage()
c.drawString(100, 750, 'Page 2')
c.save()
pdf_data = c.getpdfdata()
with open('media/test.pdf', 'wb') as f:
    f.write(pdf_data)

print('Testing...')

# Use curl
import urllib.request
import urllib.parse

url = 'http://127.0.0.1:55001/sign'
fields = [
    ('action', 'stamp'),
    ('pkcs11_lib', ''),  # empty - should fail
]

boundary = b'----WebKitFormBoundary'
body = b''
for name, value in fields:
    body += b'--' + boundary + b'\r\n'
    body += ('Content-Disposition: form-data; name="%s"\r\n\r\n' % name.encode()).encode()
    body += value.encode() + b'\r\n'

body += b'--' + boundary + b'--\r\n'

req = urllib.request.Request(url, data=body, method='POST')
req.add_header('Content-Type', 'multipart/form-data; boundary=----WebKitFormBoundary')

try:
    resp = urllib.request.urlopen(req, timeout=5)
    print('Status:', resp.status)
except urllib.error.HTTPError as e:
    print('Status:', e.code)
    print('Reason:', e.reason)

server.terminate()
server.wait()