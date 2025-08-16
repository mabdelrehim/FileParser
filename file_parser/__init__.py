"""
File Parser - A comprehensive library for parsing various file formats.

This package provides utilities for reading and extracting content from different
file formats, with support for PDF, JPEG, and PNG files.
"""

# PDF utilities
from .utils.pdf import (
    PDFUtilities,
    read_pdf,
    get_pdf_pages,
    get_pdf_metadata,
    extract_pdf_images,
)

# Image utilities
from .utils.image import (
    ImageUtilities,
    read_image,
    extract_text_from_image,
    get_image_metadata,
)

# Unified file reader
from .utils.unified_reader import (
    UnifiedFileReader,
    FileContent,
    read_file,
    detect_file_type,
    get_file_content_summary,
)

__version__ = "0.1.0"
__author__ = "Mohamed Abdelrehim"

__all__ = [
    # PDF utilities
    "PDFUtilities",
    "read_pdf",
    "get_pdf_pages", 
    "get_pdf_metadata",
    "extract_pdf_images",
    # Image utilities
    "ImageUtilities",
    "read_image",
    "extract_text_from_image",
    "get_image_metadata",
    # Unified reader
    "UnifiedFileReader",
    "FileContent",
    "read_file",
    "detect_file_type",
    "get_file_content_summary",
]