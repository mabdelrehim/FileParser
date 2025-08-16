#!/usr/bin/env python3
"""
File Content Extractor for Classification

This module takes a list of files and extracts all possible content from them.

Usage:
    python -m file_parser file1.pdf file2.jpg file3.png
"""

import argparse
import sys
from pathlib import Path
from typing import List, Dict, Any

from .utils.unified_reader import read_file
from.utils.json import clean_metadata_for_json, clean_images_for_json


# The categories we want to classify files into
FILE_CATEGORIES = [
    'invoice',
    'marketplace_listing_screenshot', 
    'chat_screenshot',
    'website_screenshot',
    'other'
]


def extract_all_content_from_file(file_path: str, extract_images: bool = True, 
                                 ocr_language: str = 'eng', quiet: bool = False) -> Dict[str, Any]:
    """
    Extract all possible content from a single file.
    
    Args:
        file_path: Path to the file to process
        extract_images: Whether to extract images from PDFs
        ocr_language: Language for OCR on image files
        quiet: Whether to use quiet mode (minimal output)
        
    Returns:
        Dictionary containing all extracted content and metadata
    """
    if not quiet:
        print(f"📄 Processing: {Path(file_path).name}")
    
    try:
        # Read the file and extract everything we can
        content = read_file(
            file_path,
            extract_images=extract_images,
            ocr_language=ocr_language
        )
        
        if content.error:
            if not quiet:
                print(f"  ❌ Error: {content.error}")
            return create_error_result(file_path, content.error)
        
        # Prepare the extracted content for classification
        result = {
            
            'file_info': {
                'file_path': str(file_path),
                'file_name': Path(file_path).name,
                'file_type': content.file_type,
                'file_size': content.metadata.get('file_size_bytes', 0)
            },
            
            'text': content.text_content,

            'images': content.images if content.images else [],

            'metadata': content.metadata or {},

            'success': True
        }
        
        if not quiet:
            print(f"  ✅ Success: read content from {result['file_info']['file_path']}")
        return result
        
    except Exception as e:
        if not quiet:
            print(f"  ❌ Error: {str(e)}")
        return create_error_result(file_path, str(e))


def create_error_result(file_path: str, error_message: str) -> Dict[str, Any]:
    """Create a result dictionary for failed file processing."""
    return {
        'file_info': {
            'file_path': str(file_path),
            'file_name': Path(file_path).name,
            'file_type': 'unknown',
            'file_size': 0
        },
        'text': "",
        'images': "",
        'metadata': {},
        'success': False,
        'error': error_message
    }


def process_file_list(file_paths: List[str], 
                     extract_images: bool = True,
                     ocr_language: str = 'eng', 
                     quiet: bool = False) -> List[Dict[str, Any]]:
    """
    Process a list of files and extract content from each one.
    
    Args:
        file_paths: List of file paths to process
        extract_images: Whether to extract images from PDFs
        ocr_language: Language for OCR on image files
        quiet: Whether to use quiet mode (minimal output)
        
    Returns:
        List of dictionaries with extracted content from each file
    """
    if not quiet:
        print(f"🚀 Starting to process {len(file_paths)} files...")
        print()
    
    results = []
    
    for i, file_path in enumerate(file_paths, 1):
        if not quiet:
            print(f"[{i}/{len(file_paths)}]", end=" ")
        
        # Check if file exists
        if not Path(file_path).exists():
            if not quiet:
                print(f"📄 {Path(file_path).name}")
                print(f"  ❌ Error: File not found")
            results.append(create_error_result(file_path, "File not found"))
            continue
        
        # Extract content from the file
        result = extract_all_content_from_file(
            file_path, 
            extract_images=extract_images, 
            ocr_language=ocr_language, 
            quiet=quiet
        )
        results.append(result)
    
    return results


def create_argument_parser() -> argparse.ArgumentParser:
    """Create and configure the argument parser."""
    parser = argparse.ArgumentParser(
        prog='file_parser',
        description='Extract content from PDF, JPEG, and PNG files for classification',
        epilog=f'Supported classification categories: {", ".join(FILE_CATEGORIES)}',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        'files',
        nargs='+',
        help='One or more files to process (PDF, JPEG, PNG)'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='output',
        help='Output directory for results (default: output)'
    )
    
    parser.add_argument(
        '--no-images',
        action='store_true',
        help='Skip image extraction from PDFs'
    )
    
    parser.add_argument(
        '--ocr-lang',
        default='eng',
        help='OCR language for image text extraction (default: eng)'
    )
    
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Quiet mode - minimal output'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='file_parser 0.1.0'
    )
    
    return parser


def main():
    """Main function - entry point for the script."""
    parser = create_argument_parser()
    args = parser.parse_args()
    
    # Validate that all files exist
    missing_files = []
    for file_path in args.files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ Error: The following files were not found:")
        for file_path in missing_files:
            print(f"  - {file_path}")
        sys.exit(1)
    
    # Process all the files
    
    results = process_file_list(
        args.files,
        extract_images=not args.no_images,
        ocr_language=args.ocr_lang,
        quiet=args.quiet
    )
    
    for result in results:
        if result['success']:
            print(f"📄 {result['file_info']}")
            print(f"  📋 Text content: {result['text']}")
            print(f"  🖼️  Images extracted: {len(result['images'])}")
        else:
            print(f"📄 {result['file_info']}")
            print(f"  ❌ Error: {result['error']}")
        print()
        print()
        print("*" * 80)
        print()
        print()
    if any(not r['success'] for r in results):
        sys.exit(1)  # Exit with error if any files failed
    


if __name__ == "__main__":
    main()



