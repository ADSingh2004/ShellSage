"""
Parser for extractable PDFs (text-based PDFs that don't need OCR)

This script processes PDFs in the database/raw/extractable/ folder.
Each PDF is parsed separately and saved as its own JSON file.
"""

import fitz  # PyMuPDF
import os
import json
import re

# Paths
raw_data_path = '../database/raw/extractable/'
processed_data_path = '../database/processed/'

def parse_generic_commands(text, filename):
    """
    Generic parser for extractable PDFs.
    Extracts command patterns from text-based PDFs.
    """
    parsed_commands = []
    lines = text.split('\n')
    
    # Try to identify command and description patterns
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Skip empty lines and very short lines
        if not line or len(line) <= 2:
            continue
        
        # Pattern 1: Command followed by description (uppercase command at start)
        match = re.match(r'^([A-Z][A-Z0-9._-]*)\s+(.+)$', line)
        if match:
            command_name = match.group(1).strip()
            description = match.group(2).strip()
            
            if len(description) > 10:
                # Determine platform from filename
                platform = "Unknown"
                if "git" in filename.lower():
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
        
        # Pattern 2: Command with dash or special characters
        match2 = re.match(r'^([a-z][a-z0-9._-]+)\s+(.+)$', line)
        if match2 and not match:
            command_name = match2.group(1).strip()
            description = match2.group(2).strip()
            
            if len(description) > 10 and len(command_name) > 2:
                # Determine platform from filename
                platform = "Unknown"
                if "git" in filename.lower():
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
    
    return parsed_commands

def extract_text_standard(doc):
    """
    Extract text from text-based PDFs using standard methods.
    """
    full_text = ""
    
    for page_num, page in enumerate(doc, 1):
        # Standard text extraction
        text = page.get_text("text")
        
        # If no text, try blocks method
        if not text.strip():
            blocks = page.get_text("blocks")
            text = "\n".join([block[4] for block in blocks if len(block) > 4])
        
        full_text += text + "\n"
    
    return full_text

def process_single_pdf(filepath, filename):
    """
    Process a single PDF file and return parsed commands.
    """
    print(f"\n{'='*60}")
    print(f"Processing: {filename}")
    print(f"{'='*60}")
    
    try:
        doc = fitz.open(filepath)
        print(f"Pages: {len(doc)}")
        
        # Extract text
        full_text = extract_text_standard(doc)
        
        # Debug: Show first 500 characters
        print(f"\n--- First 500 characters ---")
        print(full_text[:500])
        print(f"--- Total characters: {len(full_text)} ---")
        
        # Parse commands
        parsed_commands = parse_generic_commands(full_text, filename)
        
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
    
    # Get all PDF files in extractable folder
    pdf_files = [f for f in os.listdir(raw_data_path) if f.endswith('.pdf')]
    
    if not pdf_files:
        print("No PDF files found in extractable folder!")
        return
    
    print(f"\nFound {len(pdf_files)} PDF files to process:")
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
