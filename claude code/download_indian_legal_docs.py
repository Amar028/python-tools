#!/usr/bin/env python
"""
Helper script to download Indian legal documents for the knowledge base.
Note: This attempts to download from public sources, but you should verify
the authenticity and your right to use these documents.
"""

import os
import requests
import sys
from pathlib import Path

def download_file(url, filepath, description=""):
    """Download a file from URL to filepath"""
    try:
        print(f"Downloading {description} from {url}")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        print(f"Successfully downloaded to {filepath}")
        return True
    except Exception as e:
        print(f"Failed to download {description}: {str(e)}")
        return False

def download_indian_legislation():
    """Download key Indian legislation documents"""
    
    # Base directory for legal documents
    base_dir = "./indian_law_data"
    os.makedirs(base_dir, exist_ok=True)
    
    # Define documents to download (these are example URLs - verify before use)
    documents = {
        # Constitution
        "constitution/constitution.txt": {
            "url": "https://www.mea.gov.in/Images/attach/COI-English_160317101436.pdf",
            "description": "Constitution of India"
        },
        
        # IPC
        "ipc/ipc.txt": {
            "url": "https://legislative.gov.in/sites/default/files/A1860-45.pdf",
            "description": "Indian Penal Code, 1860"
        },
        
        # CrPC
        "crpc/crpc.txt": {
            "url": "https://legislative.gov.in/sites/default/files/A1974-2.pdf",
            "description": "Code of Criminal Procedure, 1973"
        },
        
        # CPC
        "cpc/cpc.txt": {
            "url": "https://legislative.gov.in/sites/default/files/A1908-5.pdf",
            "description": "Code of Civil Procedure, 1908"
        },
        
        # Evidence Act
        "evidence_act/evidence_act.txt": {
            "url": "https://legislative.gov.in/sites/default/files/A1872-1.pdf",
            "description": "Indian Evidence Act, 1872"
        },
        
        # Contract Act
        "contract_act/contract_act.txt": {
            "url": "https://legislative.gov.in/sites/default/files/A1872-9.pdf",
            "description": "Indian Contract Act, 1872"
        },
        
        # Labour Laws
        "labour_laws/factories_act.txt": {
            "url": "https://legislative.gov.in/sites/default/files/A1948-63.pdf",
            "description": "Factories Act, 1948"
        },
        
        "labour_laws/minimum_wages_act.txt": {
            "url": "https://legislative.gov.in/sites/default/files/A1948-11.pdf",
            "description": "Minimum Wages Act, 1948"
        },
        
        "labour_laws/payment_of_wages_act.txt": {
            "url": "https://legislative.gov.in/sites/default/files/A1936-4.pdf",
            "description": "Payment of Wages Act, 1936"
        },
        
        # Vehicle Act
        "vehicle_act/motor_vehicles_act.txt": {
            "url": "https://legislative.gov.in/sites/default/files/A1988-59.pdf",
            "description": "Motor Vehicles Act, 1988"
        }
    }
    
    # Try to download each document
    success_count = 0
    total_count = len(documents)
    
    for rel_path, doc_info in documents.items():
        filepath = os.path.join(base_dir, rel_path)
        
        # Skip if file already exists
        if os.path.exists(filepath):
            print(f"File already exists: {filepath}")
            success_count += 1
            continue
        
        # Try to download
        if download_file(doc_info["url"], filepath, doc_info["description"]):
            success_count += 1
        else:
            # Create a placeholder file with instructions
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"# {doc_info['description']}\n\n")
                f.write(f"PLACEHOLDER FILE - PLEASE REPLACE WITH ACTUAL CONTENT\n")
                f.write(f"Failed to download from: {doc_info['url']}\n")
                f.write(f"Please manually obtain this document from authorized sources.\n")
    
    print(f"\nDownload Summary: {success_count}/{total_count} documents processed")
    print(f"Documents saved to: {os.path.abspath(base_dir)}")
    print("\nNext Steps:")
    print("1. Check the downloaded files")
    print("2. Convert PDF files to text format for best results")
    print("3. Replace placeholder files with actual content from authorized sources")
    print("4. Run: python indian_legal_advocate_ollama.py")
    
    return success_count

def create_directory_structure():
    """Create the recommended directory structure"""
    base_dir = "./indian_law_data"
    
    directories = [
        "constitution",
        "ipc",
        "crpc", 
        "cpc",
        "evidence_act",
        "contract_act",
        "labour_laws",
        "vehicle_act",
        "other_acts",
        "supreme_court_judgments",
        "high_court_judgments",
        "legal_commentaries"
    ]
    
    for directory in directories:
        dir_path = os.path.join(base_dir, directory)
        os.makedirs(dir_path, exist_ok=True)
        
        # Create README in each directory
        readme_path = os.path.join(dir_path, "README.md")
        if not os.path.exists(readme_path):
            with open(readme_path, 'w', encoding='utf-8') as f:
                f.write(f"# {directory.replace('_', ' ').title()}\n\n")
                f.write(f"Add your {directory.replace('_', ' ')} documents here in .txt or .md format.\n")
                f.write(f"For best results, use plain text files with UTF-8 encoding.\n")
    
    print(f"Created directory structure in {os.path.abspath(base_dir)}")

def main():
    """Main function"""
    print("Indian Legal Documents Downloader")
    print("=" * 40)
    print("WARNING: This script attempts to download documents from public sources.")
    print("You MUST verify that you have the right to use these documents.")
    print("Always prefer official government sources when possible.\n")
    
    # Ask user if they want to proceed
    response = input("Do you want to continue with downloading sample documents? (y/n): ")
    if response.lower() not in ['y', 'yes']:
        print("Download cancelled.")
        return
    
    # Create directory structure
    print("\nCreating directory structure...")
    create_directory_structure()
    
    # Attempt to download documents
    print("\nAttempting to download sample legal documents...")
    download_indian_legislation()
    
    print("\n" + "=" * 40)
    print("Process complete!")
    print("=" * 40)
    print("\nIMPORTANT NEXT STEPS:")
    print("1. Verify all downloaded documents are correct and complete")
    print("2. Convert PDF files to text format (use pdftotext or similar tools)")
    print("3. Replace any placeholder files with actual content from authorized sources")
    print("4. Consider adding more comprehensive documents from official sources")
    print("5. Run the legal advocate: python indian_legal_advocate_ollama.py")

if __name__ == "__main__":
    main()