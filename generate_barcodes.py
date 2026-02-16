#!/usr/bin/env python3
"""
Generate barcode images from UPCs in CSV file and create a new spreadsheet with embedded barcodes.
Uses PIL to manually create Code128 barcodes without external barcode libraries.
"""

import csv
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage

# Code128 encoding tables
CODE128_B = {
    ' ': 0, '!': 1, '"': 2, '#': 3, '$': 4, '%': 5, '&': 6, "'": 7,
    '(': 8, ')': 9, '*': 10, '+': 11, ',': 12, '-': 13, '.': 14, '/': 15,
    '0': 16, '1': 17, '2': 18, '3': 19, '4': 20, '5': 21, '6': 22, '7': 23,
    '8': 24, '9': 25, ':': 26, ';': 27, '<': 28, '=': 29, '>': 30, '?': 31,
    '@': 32, 'A': 33, 'B': 34, 'C': 35, 'D': 36, 'E': 37, 'F': 38, 'G': 39,
    'H': 40, 'I': 41, 'J': 42, 'K': 43, 'L': 44, 'M': 45, 'N': 46, 'O': 47,
    'P': 48, 'Q': 49, 'R': 50, 'S': 51, 'T': 52, 'U': 53, 'V': 54, 'W': 55,
    'X': 56, 'Y': 57, 'Z': 58, '[': 59, '\\': 60, ']': 61, '^': 62, '_': 63,
    '`': 64, 'a': 65, 'b': 66, 'c': 67, 'd': 68, 'e': 69, 'f': 70, 'g': 71,
    'h': 72, 'i': 73, 'j': 74, 'k': 75, 'l': 76, 'm': 77, 'n': 78, 'o': 79,
    'p': 80, 'q': 81, 'r': 82, 's': 83, 't': 84, 'u': 85, 'v': 86, 'w': 87,
    'x': 88, 'y': 89, 'z': 90, '{': 91, '|': 92, '}': 93, '~': 94,
}

# Code128 bar patterns
CODE128_PATTERNS = [
    "11011001100", "11001101100", "11001100110", "10010011000", "10010001100",
    "10001001100", "10011001000", "10011000100", "10001100100", "11001001000",
    "11001000100", "11000100100", "10110011100", "10011011100", "10011001110",
    "10111001100", "10011101100", "10011100110", "11001110010", "11001011100",
    "11001001110", "11011100100", "11001110100", "11101101110", "11101001100",
    "11100101100", "11100100110", "11101100100", "11100110100", "11100110010",
    "11011011000", "11011000110", "11000110110", "10100011000", "10001011000",
    "10001000110", "10110001000", "10001101000", "10001100010", "11010001000",
    "11000101000", "11000100010", "10110111000", "10110001110", "10001101110",
    "10111011000", "10111000110", "10001110110", "11101110110", "11010001110",
    "11000101110", "11011101000", "11011100010", "11011101110", "11101011000",
    "11101000110", "11100010110", "11101101000", "11101100010", "11100011010",
    "11101111010", "11001000010", "11110001010", "10100110000", "10100001100",
    "10010110000", "10010000110", "10000101100", "10000100110", "10110010000",
    "10110000100", "10011010000", "10011000010", "10000110100", "10000110010",
    "11000010010", "11001010000", "11110111010", "11000010100", "10001111010",
    "10100111100", "10010111100", "10010011110", "10111100100", "10011110100",
    "10011110010", "11110100100", "11110010100", "11110010010", "11011011110",
    "11011110110", "11110110110", "10101111000", "10100011110", "10001011110",
    "10111101000", "10111100010", "11110101000", "11110100010", "10111011110",
    "10111101110", "11101011110", "11110101110", "11010000100", "11010010000",
    "11010011100", "1100011101011"
]

START_B = 104
STOP = 106

def encode_code128(data):
    """Encode data into Code128B barcode pattern."""
    # Start with Code128B
    values = [START_B]
    checksum = START_B
    
    # Encode data
    for i, char in enumerate(data):
        if char in CODE128_B:
            value = CODE128_B[char]
            values.append(value)
            checksum += value * (i + 1)
        else:
            # Skip invalid characters
            continue
    
    # Add checksum
    values.append(checksum % 103)
    
    # Add stop code
    values.append(STOP)
    
    # Convert to pattern
    pattern = ''.join(CODE128_PATTERNS[v] for v in values)
    
    return pattern

def create_barcode_image(data, width=400, height=150):
    """Create a barcode image from the given data."""
    pattern = encode_code128(str(data))
    
    # Calculate bar width
    bar_width = width // len(pattern)
    if bar_width < 1:
        bar_width = 1
    
    actual_width = bar_width * len(pattern)
    
    # Create image
    img = Image.new('RGB', (actual_width, height), 'white')
    draw = ImageDraw.Draw(img)
    
    # Draw bars
    x = 0
    for bit in pattern:
        if bit == '1':
            draw.rectangle([x, 0, x + bar_width - 1, height - 30], fill='black')
        x += bar_width
    
    # Add text below barcode
    try:
        font = ImageFont.load_default()
        text = str(data)
        
        # Calculate text position (centered)
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_x = (actual_width - text_width) // 2
        text_y = height - 25
        
        draw.text((text_x, text_y), text, fill='black', font=font)
    except:
        pass
    
    return img

def sanitize_filename(name):
    """Remove or replace characters that are invalid in filenames."""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    # Remove extra spaces and limit length
    name = ' '.join(name.split())
    if len(name) > 100:
        name = name[:100]
    return name.strip() or 'unnamed'

def generate_barcodes_from_csv(csv_path, output_dir='barcodes', output_excel='barcodes_spreadsheet.xlsx'):
    """
    Read CSV file, generate barcode images from UPC column, and create Excel spreadsheet.
    
    Args:
        csv_path: Path to the input CSV file
        output_dir: Directory to save barcode images
        output_excel: Path to output Excel file
    """
    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(exist_ok=True)
    
    # Read CSV file
    items_data = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            upc = row.get('UPC', '').strip()
            item_name = row.get('Item', '').strip()
            
            # Skip rows without UPC or item name
            if not upc or not item_name:
                continue
            
            items_data.append({
                'upc': upc,
                'item_name': item_name
            })
    
    print(f"Found {len(items_data)} items with valid UPC codes")
    
    # Generate barcodes
    barcode_files = []
    for idx, item in enumerate(items_data, 1):
        upc = item['upc']
        item_name = item['item_name']
        
        # Sanitize filename
        safe_filename = sanitize_filename(item_name)
        output_path = os.path.join(output_dir, f"{safe_filename}.png")
        
        try:
            # Generate barcode image
            img = create_barcode_image(upc)
            img.save(output_path)
            
            barcode_files.append({
                'item_name': item_name,
                'upc': upc,
                'image_path': output_path
            })
            
            print(f"[{idx}/{len(items_data)}] Generated barcode for: {item_name}")
            
        except Exception as e:
            print(f"Error generating barcode for {item_name} (UPC: {upc}): {str(e)}")
            continue
    
    print(f"\nSuccessfully generated {len(barcode_files)} barcodes")
    
    # Create Excel spreadsheet with barcodes
    wb = Workbook()
    ws = wb.active
    ws.title = "Barcodes"
    
    # Set column headers
    ws['A1'] = 'Item'
    ws['B1'] = 'Barcode'
    ws['C1'] = 'UPC'
    
    # Make headers bold
    for cell in ['A1', 'B1', 'C1']:
        ws[cell].font = ws[cell].font.copy(bold=True)
    
    # Set column widths
    ws.column_dimensions['A'].width = 50
    ws.column_dimensions['B'].width = 35
    ws.column_dimensions['C'].width = 20
    
    # Add data and images
    row_num = 2
    for idx, item in enumerate(barcode_files, 1):
        # Add item name and UPC
        ws[f'A{row_num}'] = item['item_name']
        ws[f'C{row_num}'] = item['upc']
        
        # Add barcode image
        try:
            img = XLImage(item['image_path'])
            # Scale image to fit in cell
            img.width = 240
            img.height = 100
            ws.add_image(img, f'B{row_num}')
            
            # Set row height to accommodate image
            ws.row_dimensions[row_num].height = 75
            
            print(f"[{idx}/{len(barcode_files)}] Added to spreadsheet: {item['item_name']}")
            
        except Exception as e:
            print(f"Error adding image to Excel for {item['item_name']}: {str(e)}")
        
        row_num += 1
    
    # Save Excel file
    wb.save(output_excel)
    print(f"\nExcel spreadsheet saved to: {output_excel}")
    print(f"Barcode images saved to: {output_dir}/")
    
    return len(barcode_files)

if __name__ == "__main__":
    # Input CSV file path
    csv_file = "input.csv"
    
    # Output paths
    output_directory = "barcodes"
    output_spreadsheet = "barcodes_spreadsheet.xlsx"
    
    print("=" * 60)
    print("BARCODE GENERATOR")
    print("=" * 60)
    print(f"Input CSV: {csv_file}")
    print(f"Output Directory: {output_directory}/")
    print(f"Output Spreadsheet: {output_spreadsheet}")
    print("=" * 60)
    print()
    
    # Generate barcodes
    count = generate_barcodes_from_csv(csv_file, output_directory, output_spreadsheet)
    
    print()
    print("=" * 60)
    print("PROCESS COMPLETE")
    print("=" * 60)
    print(f"✓ Generated {count} barcodes")
    print(f"✓ Barcode images saved to: {output_directory}/")
    print(f"✓ Excel spreadsheet saved to: {output_spreadsheet}")
    print("=" * 60)