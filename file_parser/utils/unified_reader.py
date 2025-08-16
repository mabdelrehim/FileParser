"""
Unified file reader for handling PDF, JPEG, and PNG files.

This module provides a single interface to read and extract content from
various file types, automatically detecting the file type and using the
appropriate processing method.
"""

import mimetypes
from pathlib import Path
from typing import Dict, List, Optional, Union, Any, Tuple
import logging

from .pdf import PDFUtilities
from .image import ImageUtilities

# Set up logging
logger = logging.getLogger(__name__)


class FileContent:
    """Container for file content and metadata."""
    
    def __init__(self, file_path: Union[str, Path]):
        self.file_path = Path(file_path)
        self.file_type: Optional[str] = None
        self.text_content: str = ""
        self.metadata: Dict[str, Any] = {}
        self.pages: List[str] = []
        self.images: List[Dict[str, Any]] = []
        self.raw_content: Any = None
        self.error: Optional[str] = None
    
    def __str__(self) -> str:
        """String representation of file content."""
        return f"FileContent(file_path='{self.file_path}', file_type='{self.file_type}', text_length={len(self.text_content)})"
    
    def __repr__(self) -> str:
        return self.__str__()


class UnifiedFileReader:
    """A unified file reader that can handle PDF, JPEG, and PNG files."""
    
    def __init__(self):
        """Initialize the unified file reader."""
        self.pdf_utils = None
        self.image_utils = None
        
        # Initialize PDF utilities
        try:
            self.pdf_utils = PDFUtilities()
        except ImportError as e:
            logger.warning(f"PDF utilities not available: {e}")
        
        # Initialize image utilities
        try:
            self.image_utils = ImageUtilities()
        except ImportError as e:
            logger.warning(f"Image utilities not available: {e}")
    
    def detect_file_type(self, file_path: Union[str, Path]) -> str:
        """
        Detect the file type based on extension and MIME type.
        
        Args:
            file_path: Path to the file
        
        Returns:
            File type ('pdf', 'jpeg', 'png', or 'unknown')
        """
        file_path = Path(file_path)
        
        # Check file extension
        extension = file_path.suffix.lower()
        
        if extension == '.pdf':
            return 'pdf'
        elif extension in ['.jpg', '.jpeg']:
            return 'jpeg'
        elif extension == '.png':
            return 'png'
        
        # Try MIME type detection
        mime_type, _ = mimetypes.guess_type(str(file_path))
        
        if mime_type:
            if mime_type == 'application/pdf':
                return 'pdf'
            elif mime_type in ['image/jpeg', 'image/jpg']:
                return 'jpeg'
            elif mime_type == 'image/png':
                return 'png'
        
        return 'unknown'
    
    def read_file(self, file_path: Union[str, Path], 
                  extract_images: bool = True,
                  ocr_language: str = 'eng') -> FileContent:
        """
        Read and extract content from a file (PDF, JPEG, or PNG).
        
        Args:
            file_path: Path to the file
            extract_images: Whether to extract images from PDFs
            ocr_language: Language for OCR on image files
        
        Returns:
            FileContent object with extracted content
        
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file type is not supported
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        content = FileContent(file_path)
        content.file_type = self.detect_file_type(file_path)
        
        try:
            if content.file_type == 'pdf':
                content = self._read_pdf(content, extract_images)
            elif content.file_type in ['jpeg', 'png']:
                content = self._read_image(content, ocr_language)
            else:
                raise ValueError(f"Unsupported file type: {content.file_type}")
        
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            content.error = str(e)
        
        return content
    
    def _read_pdf(self, content: FileContent, 
                  extract_images: bool) -> FileContent:
        """Read content from a PDF file."""
        if not self.pdf_utils:
            raise ImportError("PDF utilities are not available")
        
        # Extract text
        content.text_content = self.pdf_utils.read_pdf_text(content.file_path)
        
        # Extract pages
        content.pages = self.pdf_utils.extract_text_by_page(content.file_path)
        
        # Extract metadata
        content.metadata = self.pdf_utils.get_pdf_metadata(content.file_path)
        
        # Extract images if requested
        if extract_images:
            try:
                content.images = self.pdf_utils.extract_images(content.file_path)
            except ImportError:
                logger.warning("Image extraction not available (PyMuPDF not installed)")
            except Exception as e:
                logger.warning(f"Error extracting images: {e}")
        
        return content
    
    def _read_image(self, content: FileContent, ocr_language: str) -> FileContent:
        """Read content from an image file."""
        if not self.image_utils:
            raise ImportError("Image utilities are not available")
        
        # Load the image and create image data dictionary
        image_obj = self.image_utils.read_image(content.file_path)
        
        # Create image data dictionary with the actual image object
        image_data = {
            'page': 1,  # Images are single page
            'index': 0,
            'width': image_obj.width,
            'height': image_obj.height,
            'format': image_obj.format,
            'mode': image_obj.mode,
            'image_object': image_obj  # Store the actual PIL Image object
        }
        
        content.images = [image_data]
        
        # Extract metadata
        content.metadata = self.image_utils.get_image_metadata(content.file_path)
        
        # Extract text using OCR (with graceful failure handling)
        try:
            content.text_content = self.image_utils.extract_text_from_image(
                content.file_path, language=ocr_language
            )
        except ImportError:
            logger.warning("OCR not available (pytesseract not installed)")
            content.text_content = ""
        except Exception as e:
            logger.warning(f"OCR extraction failed: {e}")
            content.text_content = ""
        
        return content
    
    def read_multiple_files(self, file_paths: List[Union[str, Path]],
                           **kwargs) -> List[FileContent]:
        """
        Read multiple files and return their contents.
        
        Args:
            file_paths: List of file paths to read
            **kwargs: Additional arguments passed to read_file
        
        Returns:
            List of FileContent objects
        """
        contents = []
        
        for file_path in file_paths:
            try:
                content = self.read_file(file_path, **kwargs)
                contents.append(content)
            except Exception as e:
                logger.error(f"Error reading file {file_path}: {e}")
                content = FileContent(file_path)
                content.error = str(e)
                contents.append(content)
        
        return contents
    
    def get_supported_file_types(self) -> List[str]:
        """
        Get a list of supported file types.
        
        Returns:
            List of supported file extensions
        """
        supported = []
        
        if self.pdf_utils:
            supported.append('.pdf')
        
        if self.image_utils:
            supported.extend(['.jpg', '.jpeg', '.png'])
        
        return supported
    
    def get_capabilities(self) -> Dict[str, Any]:
        """
        Get information about available capabilities.
        
        Returns:
            Dictionary with capability information
        """
        capabilities = {
            'pdf_available': self.pdf_utils is not None,
            'image_available': self.image_utils is not None,
            'supported_extensions': self.get_supported_file_types()
        }
        
        if self.pdf_utils:
            capabilities['pdf_capabilities'] = self.pdf_utils.check_dependencies()
        
        if self.image_utils:
            capabilities['image_capabilities'] = self.image_utils.check_dependencies()
        
        return capabilities


# Convenience functions for direct use
def read_file(file_path: Union[str, Path], **kwargs) -> FileContent:
    """
    Convenience function to read a file and extract its content.
    
    Args:
        file_path: Path to the file
        **kwargs: Additional arguments for file reading
    
    Returns:
        FileContent object with extracted content
    """
    reader = UnifiedFileReader()
    return reader.read_file(file_path, **kwargs)


def detect_file_type(file_path: Union[str, Path]) -> str:
    """
    Convenience function to detect file type.
    
    Args:
        file_path: Path to the file
    
    Returns:
        Detected file type
    """
    reader = UnifiedFileReader()
    return reader.detect_file_type(file_path)


def get_file_content_summary(file_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Get a summary of file content without full extraction.
    
    Args:
        file_path: Path to the file
    
    Returns:
        Dictionary with file summary information
    """
    reader = UnifiedFileReader()
    file_type = reader.detect_file_type(file_path)
    
    summary = {
        'file_path': str(file_path),
        'file_type': file_type,
        'file_size_bytes': Path(file_path).stat().st_size if Path(file_path).exists() else 0
    }
    
    try:
        if file_type == 'pdf' and reader.pdf_utils:
            metadata = reader.pdf_utils.get_pdf_metadata(file_path)
            summary.update({
                'num_pages': metadata.get('num_pages', 0),
                'is_encrypted': metadata.get('is_encrypted', False),
                'title': metadata.get('title', ''),
                'author': metadata.get('author', '')
            })
        
        elif file_type in ['jpeg', 'png'] and reader.image_utils:
            metadata = reader.image_utils.get_image_metadata(file_path)
            summary.update({
                'width': metadata.get('width', 0),
                'height': metadata.get('height', 0),
                'format': metadata.get('format', ''),
                'mode': metadata.get('mode', '')
            })
    
    except Exception as e:
        summary['error'] = str(e)
    
    return summary
