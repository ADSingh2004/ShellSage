"""
Parser for image-based PDFs (requires OCR)

This script processes PDFs in the database/raw/image-based/ folder.
Each PDF is parsed separately using OCR and saved as its own JSON file.
"""

import fitz  # PyMuPDF
import os
import json
import re
from PIL import Image
import pytesseract
import io

# Paths
raw_data_path = '../database/raw/image-based/'
processed_data_path = '../database/processed/'

def parse_commands_from_ocr(text, filename):
    """
    Parse commands from OCR-extracted text.
    Handles various command formats from image-based PDFs.
    """
    parsed_commands = []
    lines = text.split('\n')
    
    # Try to identify command and description patterns
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Skip empty lines, headers, and very short lines
        if not line or len(line) <= 2:
            continue
        
        # Skip common headers and noise
        if any(skip in line for skip in ['CMD', 'SS64', 'How-to', 'http', 'PM', 'AM']):
            continue
        
        # Pattern 1: UPPERCASE command followed by description
        match = re.match(r'^([A-Z][A-Z0-9._-]*)\s+(.+)$', line)
        if match:
            command_name = match.group(1).strip()
            description = match.group(2).strip()
            
            # Validate description length and content
            if len(description) > 10 and not description.startswith('http'):
                # Determine platform from filename
                platform = "Unknown"
                if "git" in filename.lower() and "bash" in filename.lower():
                    platform = "Git Bash"
                elif "cmd" in filename.lower() or "windows" in filename.lower():
                    platform = "CMD"
                elif "powershell" in filename.lower():
                    platform = "PowerShell"
                elif "bash" in filename.lower() or "linux" in filename.lower():
                    platform = "Bash"
                
                command_dict = {
                    "command": command_name,
                    "description": description,
                    "platform": platform,
                    "example": f"{command_name}",
                    "flags": [],
                    "category": platform.lower().replace(" ", "_"),
                    "source_file": filename
                }
                parsed_commands.append(command_dict)
        
        # Pattern 2: lowercase commands (common in bash/git)
        match2 = re.match(r'^([a-z][a-z0-9._-]+)\s+(.+)$', line)
        if match2 and not match:
            command_name = match2.group(1).strip()
            description = match2.group(2).strip()
            
            # Validate
            if len(description) > 10 and len(command_name) > 2:
                # Determine platform from filename
                platform = "Unknown"
                if "git" in filename.lower() and "bash" in filename.lower():
                    platform = "Git Bash"
                elif "cmd" in filename.lower():
                    platform = "CMD"
                elif "powershell" in filename.lower():
                    platform = "PowerShell"
                elif "bash" in filename.lower() or "linux" in filename.lower():
                    platform = "Bash"
                
                command_dict = {
                    "command": command_name,
                    "description": description,
                    "platform": platform,
                    "example": f"{command_name}",
                    "flags": [],
                    "category": platform.lower().replace(" ", "_"),
                    "source_file": filename
                }
                parsed_commands.append(command_dict)
    
    return parsed_commands

def extract_text_with_ocr(doc, filename):
    """
    Extract text from image-based PDFs using OCR.
    """
    full_text = ""
    
    for page_num, page in enumerate(doc, 1):
        # Try standard text extraction first
        text = page.get_text("text")
        
        # If no text found, use OCR
        if not text.strip():
            print(f"  Page {page_num}: Using OCR...")
            
            # Convert PDF page to image with higher resolution for better OCR
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom
            img_data = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_data))
            
            # Use Tesseract OCR
            try:
                text = pytesseract.image_to_string(img, config='--psm 6')
                print(f"  Page {page_num}: Extracted {len(text)} characters")
            except Exception as e:
                print(f"  Page {page_num}: OCR failed - {e}")
                text = ""
        else:
            print(f"  Page {page_num}: Text extracted directly ({len(text)} chars)")
        
        full_text += text + "\n"
    
    return full_text

def process_single_pdf(filepath, filename):
    """
    Process a single image-based PDF file and return parsed commands.
    """
    print(f"\n{'='*60}")
    print(f"Processing: {filename}")
    print(f"{'='*60}")
    
    try:
        doc = fitz.open(filepath)
        print(f"Pages: {len(doc)}")
        
        # Extract text using OCR
        full_text = extract_text_with_ocr(doc, filename)
        
        # Debug: Show first 500 characters
        print(f"\n--- First 500 characters ---")
        print(full_text[:500])
        print(f"--- Total characters: {len(full_text)} ---")
        
        # Parse commands
        parsed_commands = parse_commands_from_ocr(full_text, filename)
        
        print(f"\n✓ Extracted {len(parsed_commands)} commands")
        
        # Show first 3 commands as sample
        if parsed_commands:
            print("\n--- Sample commands ---")
            for cmd in parsed_commands[:3]:
                print(f"  • {cmd['command']}: {cmd['description'][:60]}...")
        
        doc.close()
        return parsed_commands
        
    except Exception as e:
        print(f"✗ Error processing {filename}: {e}")
        return []

def main():
    """Main execution function."""
    
    # Create processed directory if it doesn't exist
    os.makedirs(processed_data_path, exist_ok=True)
    
    # Get all PDF files in image-based folder
    pdf_files = [f for f in os.listdir(raw_data_path) if f.endswith('.pdf')]
    
    if not pdf_files:
        print("No PDF files found in image-based folder!")
        return
    
    print(f"\nFound {len(pdf_files)} image-based PDF files to process:")
    for pdf in pdf_files:
        print(f"  • {pdf}")
    
    # Process each PDF separately
    for pdf_file in pdf_files:
        filepath = os.path.join(raw_data_path, pdf_file)
        
        # Parse the PDF
        commands = process_single_pdf(filepath, pdf_file)
        
        # Save to separate JSON file
        if commands:
            # Create output filename based on input PDF name
            output_name = pdf_file.replace('.pdf', '.json')
            output_path = os.path.join(processed_data_path, output_name)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(commands, f, indent=4, ensure_ascii=False)
            
            print(f"✓ Saved to: {output_name}")
        else:
            print(f"⚠ No commands extracted from {pdf_file}")
    
    print(f"\n{'='*60}")
    print("Processing complete!")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()
