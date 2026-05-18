# Guide to Obtaining Indian Legal Documents for Knowledge Base

This guide helps you legally obtain Indian legal documents to build a comprehensive knowledge base for the Indian Legal Advocate RAG system.

## ⚠️ Important Legal Notice

**Only download documents from official, authorized sources that permit redistribution and use.** Always respect copyright laws and terms of use. The documents you add to your knowledge base should be:
1. Legally obtained from authorized sources
2. Used only for personal/educational purposes with this RAG system
3. Not redistributed or used commercially without proper authorization

## Official Sources for Indian Legal Documents

### 1. Constitution of India
- **Source**: https://www.indiacode.nic.in/handle/123456789/1362?view_type=browse
- **Alternative**: https://www.mea.gov.in/Images/attach/COI-English_160317101436.pdf
- **Format**: PDF (convert to text for best results)

### 2. Indian Penal Code (IPC)
- **Source**: https://www.indiacode.nic.in/handle/123456789/1536?view_type=browse
- **Alternative**: https://legislative.gov.in/sites/default/files/A1860-45.pdf
- **Format**: PDF

### 3. Code of Criminal Procedure (CrPC)
- **Source**: https://www.indiacode.nic.in/handle/123456789/1752?view_type=browse
- **Alternative**: https://legislative.gov.in/sites/default/files/A1974-2.pdf
- **Format**: PDF

### 4. Code of Civil Procedure (CPC)
- **Source**: https://www.indiacode.nic.in/handle/123456789/1753?view_type=browse
- **Alternative**: https://legislative.gov.in/sites/default/files/A1908-5.pdf
- **Format**: PDF

### 5. Indian Evidence Act
- **Source**: https://www.indiacode.nic.in/handle/123456789/1537?view_type=browse
- **Alternative**: https://legislative.gov.in/sites/default/files/A1872-1.pdf
- **Format**: PDF

### 6. Indian Contract Act, 1872
- **Source**: https://www.indiacode.nic.in/handle/123456789/1534?view_type=browse
- **Alternative**: https://legislative.gov.in/sites/default/files/A1872-9.pdf
- **Format**: PDF

### 7. Labour Laws (Key Acts)
#### Factories Act, 1948
- Source: https://www.indiacode.nic.in/handle/123456789/1460?view_type=browse

#### Minimum Wages Act, 1948
- Source: https://www.indiacode.nic.in/handle/123456789/1178?view_type=browse

#### Payment of Wages Act, 1936
- Source: https://www.indiacode.nic.in/handle/123456789/1166?view_type=browse

#### Employees' Provident Funds Act, 1952
- Source: https://www.indiacode.nic.in/handle/123456789/1601?view_type=browse

#### Employees' State Insurance Act, 1948
- Source: https://www.indiacode.nic.in/handle/123456789/1599?view_type=browse

#### Industrial Disputes Act, 1947
- Source: https://www.indiacode.nic.in/handle/123456789/1499?view_type=browse

### 8. Motor Vehicles Act, 1988
- **Source**: https://www.indiacode.nic.in/handle/123456789/1507?view_type=browse
- **Alternative**: https://legislative.gov.in/sites/default/files/A1988-59.pdf
- **Format**: PDF

### 9. Other Important Acts
#### Companies Act, 2013
- Source: https://www.indiacode.nic.in/handle/123456789/1706?view_type=browse

#### Income Tax Act, 1961
- Source: https://www.indiacode.nic.in/handle/123456789/1225?view_type=browse

#### Goods and Services Tax (GST) Act, 2017
- Source: https://www.indiacode.nic.in/handle/123456789/1730?view_type=browse

#### Right to Information Act, 2005
- Source: https://www.indiacode.nic.in/handle/123456789/1163?view_type=browse

#### Information Technology Act, 2000
- Source: https://www.indiacode.nic.in/handle/123456789/1165?view_type=browse

## Government Portals for Legal Documents

### 1. India Code Portal
- **Website**: https://www.indiacode.nic.in
- **Description**: Official repository of all Central Acts of Parliament
- **Features**: Search by year, act name, chapter; download in PDF format

### 2. Legislative Department Website
- **Website**: https://legislative.gov.in
- **Description**: Official site of the Legislative Department, Ministry of Law and Justice
- **Features**: Download bare acts, Constitution, orders, notifications

### 3. Official Gazette
- **Website**: https://egazette.nic.in
- **Description**: Official publication of Government of India
- **Features**: Latest notifications, amendments, rules

### 4. Supreme Court of India
- **Website**: https://main.sci.gov.in
- **Features**: Judgments, orders, cause lists
- **Note**: Judgments are typically copyrighted but can be used for personal research

### 5. Various High Court Websites
- Most High Courts have websites with judgments and orders
- Example: Delhi High Court - https://delhihighcourt.nic.in

## How to Prepare Documents for the RAG System

### Step 1: Download Documents
1. Visit the official sources listed above
2. Download PDF versions of the acts/codes you want
3. Save them to a temporary folder

### Step 2: Convert to Text Format
For best results with the RAG system, convert PDFs to plain text:

#### Using Python (if you have Python installed):
```python
# Save this as pdf_to_txt.py
import PyPDF2
import os

def convert_pdf_to_txt(pdf_path, txt_path):
    with open(pdf_path, 'rb') as pdf_file:
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
    
    with open(txt_path, 'w', encoding='utf-8') as txt_file:
        txt_file.write(text)

# Convert all PDFs in a folder
input_folder = "downloaded_pdfs"
output_folder = "text_documents"

os.makedirs(output_folder, exist_ok=True)

for filename in os.listdir(input_folder):
    if filename.endswith(".pdf"):
        pdf_path = os.path.join(input_folder, filename)
        txt_path = os.path.join(output_folder, filename.replace(".pdf", ".txt"))
        convert_pdf_to_txt(pdf_path, txt_path)
        print(f"Converted: {filename}")
```

#### Using Online Tools:
- SmallPDF: https://smallpdf.com/pdf-to-word
- ILovePDF: https://www.ilovepdf.com/pdf_to_word
- Adobe Acrobat Online: https://acrobat.adobe.com/us/en/pdf-to-word.html

### Step 3: Clean and Organize Documents
1. Remove headers/footers, page numbers, watermarks
2. Ensure proper encoding (UTF-8 recommended)
3. Organize by subject area in folders:
   ```
   indian_law_data/
   ├── constitution/
   │   └── constitution.txt
   ├── ipc/
   │   ├── ipc.txt
   │   └── ipc_sections/ (optional: separate files for each section)
   ├── crpc/
   │   └── crpc.txt
   ├── labour_laws/
   │   ├── factories_act.txt
   │   ├── minimum_wages_act.txt
   │   └── ...
   ├── vehicle_act/
   │   └── motor_vehicles_act.txt
   └── other_acts/
       ├── contract_act.txt
       ├── evidence_act.txt
       └── ...
   ```

### Step 4: Verify Document Quality
1. Check that text is readable and not garbled
2. Ensure important sections (like definitions, schedules) are included
3. Verify that the document contains the full text, not just excerpts
4. Check for completeness of chapters/sections

## Automated Download Script

I've created a helper script that attempts to download documents from known public sources. However, please note:

1. Some government sites may block automated downloads
2. Always verify the authenticity of downloaded documents
3. Check that you have the right to use the documents for your intended purpose

See `download_indian_legal_docs.py` for an automated downloading helper.

## Building Your Knowledge Base

Once you have your documents prepared:

1. Place them in the `./indian_law_data/` directory using the suggested folder structure
2. Run the Indian Legal Advocate system:
   ```bash
   python indian_legal_advocate_ollama.py
   ```
3. The system will automatically load and index your documents
4. You can then ask questions about any area of law you've included

## Tips for Comprehensive Coverage

### For IPC:
- Include all chapters (Introduction, General Explanations, Punishments, General Exceptions, etc.)
- Consider including illustrations where they help explain sections

### For Constitution:
- Include Preamble, all Parts (I-XXII), Schedules (I-XII), Appendices
- Include important amendments (especially those affecting fundamental rights)

### For Labour Laws:
- Focus on the major acts that cover most employment scenarios
- Include rules and regulations where available (often as separate notifications)

### For Vehicle Act:
- Include all chapters related to licensing, registration, traffic laws, penalties
- Include Central Motor Vehicle Rules if available

### General Approach:
1. Start with the "bare act" (the main legislative text)
2. Add important rules/regulations if available
3. Consider adding landmark judgments for interpretation (if legally permissible)
4. Include schedules and appendices - they often contain important details

## Maintenance and Updates

1. **Regular Updates**: Laws change frequently - schedule regular updates (quarterly/bi-annually)
2. **Amendments**: When downloading updated acts, ensure they include latest amendments
3. **Version Control**: Consider keeping track of which version/year of each act you have
4. **Notifications**: For subordinate legislation (rules, regulations), check official gazettes regularly

## Alternative: Using Existing Collections

If compiling documents manually is too time-consuming, consider:

1. **Legal Information Institutes**: Some universities and legal organizations provide compiled collections
2. **Open Legal Data Projects**: Look for projects that have already compiled and cleaned Indian legal texts
3. **Professional Legal Databases**: While often subscription-based, some offer trial access or limited free tiers

Remember: Always verify that you have the right to use any third-party compilation in your RAG system.

---

**Final Reminder**: The quality of your legal advice from the RAG system depends directly on the quality and completeness of your knowledge base. Invest time in gathering accurate, complete, and up-to-date legal documents from authorized sources for the best results.