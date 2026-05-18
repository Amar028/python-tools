import io
import os
import shutil
from reportlab.pdfgen import canvas
from dsc_signer import stamp_pdf, sign_pdf, calculate_signature_box
from pyhanko.sign import signers

# Create test PDF in media folder
c = canvas.Canvas(io.BytesIO())
c.drawString(100, 750, 'Page 1')
c.showPage()
c.drawString(100, 750, 'Page 2')
c.showPage()
c.drawString(100, 750, 'Page 3')
c.save()

os.chdir('media')
with open('test.pdf', 'wb') as f:
    f.write(c.getpdfdata())

signer = signers.SimpleSigner.load('../test_key.pem', '../test_cert.pem')

print('1. Stamp on left')
shutil.copy('test.pdf', 'step1.pdf')
stamp_pdf('step1.pdf', 'out1.pdf', signer_name='Step1', skip_first=True, position='left')

print('2. Stamp + Sign on right')
shutil.copy('out1.pdf', 'step2.pdf')
stamp_pdf('step2.pdf', 'out2.pdf', signer_name='Step2', skip_first=True, position='right')
box = calculate_signature_box('out2.pdf', position='right')
sign_pdf('out2.pdf', 'out2_signed.pdf', signer=signer, field_name='Signature_Right', box=box, signer_name='Step2')

print('3. Sign on left')
box = calculate_signature_box('out2_signed.pdf', position='left')
sign_pdf('out2_signed.pdf', 'wf_final.pdf', signer=signer, field_name='Signature_Left', box=box, signer_name='Step3')

print('Done! media/wf_final.pdf')

os.chdir('..')