"""
PDF utility functions for reading and extracting content from PDF files.

This module provides comprehensive utilities to handle various types of PDF files,
including text extraction, metadata retrieval, and image extraction.
"""

import io
import logging
from pathlib import Path
from typing import Dict, List, Optional, Union, Tuple, Any
import warnings

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore")

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

# Set up logging
logger = logging.getLogger(__name__)


class PDFUtilities:
    """A comprehensive PDF utility class for reading and extracting content from PDF files."""
    
    def __init__(self):
        """Initialize PDFUtilities and check for available libraries."""
        self.available_libraries = {
            'pypdf2': PYPDF2_AVAILABLE,
            'pdfplumber': PDFPLUMBER_AVAILABLE,
            'pymupdf': PYMUPDF_AVAILABLE
        }
        
        if not any(self.available_libraries.values()):
            raise ImportError(
                "No PDF libraries available. Please install at least one of: "
                "PyPDF2, pdfplumber, or PyMuPDF"
            )
    
    def check_dependencies(self) -> Dict[str, bool]:
        """Check which PDF libraries are available."""
        return self.available_libraries.copy()
    
    def read_pdf_text(self, file_path: Union[str, Path], method: str = 'auto') -> str:
        """
        Extract text from a PDF file using the specified method.
        
        Args:
            file_path: Path to the PDF file
            method: Method to use ('auto', 'pypdf2', 'pdfplumber', 'pymupdf')
        
        Returns:
            Extracted text as a string
        
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the specified method is not available
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"PDF file not found: {file_path}")
        
        if method == 'auto':
            # Try methods in order of preference
            if PDFPLUMBER_AVAILABLE:
                return self._extract_text_pdfplumber(file_path)
            elif PYMUPDF_AVAILABLE:
                return self._extract_text_pymupdf(file_path)
            elif PYPDF2_AVAILABLE:
                return self._extract_text_pypdf2(file_path)
        else:
            method_map = {
                'pypdf2': self._extract_text_pypdf2,
                'pdfplumber': self._extract_text_pdfplumber,
                'pymupdf': self._extract_text_pymupdf
            }
            
            if method not in method_map:
                raise ValueError(f"Unknown method: {method}")
            
            if not self.available_libraries.get(method, False):
                raise ValueError(f"Method '{method}' is not available. Please install the required library.")
            
            return method_map[method](file_path)
        
        raise RuntimeError("No PDF processing method available")
    
    def _extract_text_pypdf2(self, file_path: Path) -> str:
        """Extract text using PyPDF2."""
        if not PYPDF2_AVAILABLE:
            raise ImportError("PyPDF2 is not installed")
        
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            logger.error(f"Error extracting text with PyPDF2: {e}")
            raise
        
        return text.strip()
    
    def _extract_text_pdfplumber(self, file_path: Path) -> str:
        """Extract text using pdfplumber."""
        if not PDFPLUMBER_AVAILABLE:
            raise ImportError("pdfplumber is not installed")
        
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.error(f"Error extracting text with pdfplumber: {e}")
            raise
        
        return text.strip()
    
    def _extract_text_pymupdf(self, file_path: Path) -> str:
        """Extract text using PyMuPDF."""
        if not PYMUPDF_AVAILABLE:
            raise ImportError("PyMuPDF is not installed")
        
        text = ""
        try:
            pdf_document = fitz.open(file_path)
            for page_num in range(pdf_document.page_count):
                page = pdf_document[page_num]
                text += page.get_text() + "\n"
            pdf_document.close()
        except Exception as e:
            logger.error(f"Error extracting text with PyMuPDF: {e}")
            raise
        
        return text.strip()
    
    def get_pdf_metadata(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Extract metadata from a PDF file.
        
        Args:
            file_path: Path to the PDF file
        
        Returns:
            Dictionary containing PDF metadata
        """
        file_path = Path(file_path)
        metadata = {}
        
        try:
            if PYPDF2_AVAILABLE:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    metadata.update({
                        'num_pages': len(pdf_reader.pages),
                        'is_encrypted': pdf_reader.is_encrypted
                    })
                    
                    if pdf_reader.metadata:
                        metadata.update({
                            'title': pdf_reader.metadata.get('/Title', ''),
                            'author': pdf_reader.metadata.get('/Author', ''),
                            'subject': pdf_reader.metadata.get('/Subject', ''),
                            'creator': pdf_reader.metadata.get('/Creator', ''),
                            'producer': pdf_reader.metadata.get('/Producer', ''),
                            'creation_date': pdf_reader.metadata.get('/CreationDate', ''),
                            'modification_date': pdf_reader.metadata.get('/ModDate', '')
                        })
            
            elif PYMUPDF_AVAILABLE:
                pdf_document = fitz.open(file_path)
                metadata.update({
                    'num_pages': pdf_document.page_count,
                    'is_encrypted': pdf_document.needs_pass
                })
                
                doc_metadata = pdf_document.metadata
                metadata.update({
                    'title': doc_metadata.get('title', ''),
                    'author': doc_metadata.get('author', ''),
                    'subject': doc_metadata.get('subject', ''),
                    'creator': doc_metadata.get('creator', ''),
                    'producer': doc_metadata.get('producer', ''),
                    'creation_date': doc_metadata.get('creationDate', ''),
                    'modification_date': doc_metadata.get('modDate', '')
                })
                pdf_document.close()
        
        except Exception as e:
            logger.error(f"Error extracting metadata: {e}")
            metadata['error'] = str(e)
        
        return metadata
    
    def extract_text_by_page(self, file_path: Union[str, Path], 
                           method: str = 'auto') -> List[str]:
        """
        Extract text from each page separately.
        
        Args:
            file_path: Path to the PDF file
            method: Method to use for extraction
        
        Returns:
            List of strings, each containing text from one page
        """
        file_path = Path(file_path)
        pages = []
        
        if method == 'auto':
            if PDFPLUMBER_AVAILABLE:
                method = 'pdfplumber'
            elif PYMUPDF_AVAILABLE:
                method = 'pymupdf'
            elif PYPDF2_AVAILABLE:
                method = 'pypdf2'
        
        try:
            if method == 'pdfplumber' and PDFPLUMBER_AVAILABLE:
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text() or ""
                        pages.append(page_text)
            
            elif method == 'pymupdf' and PYMUPDF_AVAILABLE:
                pdf_document = fitz.open(file_path)
                for page_num in range(pdf_document.page_count):
                    page = pdf_document[page_num]
                    pages.append(page.get_text())
                pdf_document.close()
            
            elif method == 'pypdf2' and PYPDF2_AVAILABLE:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        pages.append(page.extract_text())
        
        except Exception as e:
            logger.error(f"Error extracting text by page: {e}")
            raise
        
        return pages
    
    def extract_images(self, file_path: Union[str, Path], 
                      output_dir: Optional[Union[str, Path]] = None) -> List[Dict[str, Any]]:
        """
        Extract images from PDF using PyMuPDF.
        
        Args:
            file_path: Path to the PDF file
            output_dir: Directory to save extracted images (optional)
        
        Returns:
            List of dictionaries containing image information
        """
        if not PYMUPDF_AVAILABLE:
            raise ImportError("PyMuPDF is required for image extraction")
        
        file_path = Path(file_path)
        images = []
        
        if output_dir:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
        
        try:
            pdf_document = fitz.open(file_path)
            
            for page_num in range(pdf_document.page_count):
                page = pdf_document[page_num]
                image_list = page.get_images()
                
                for img_index, img in enumerate(image_list):
                    xref = img[0]
                    pix = fitz.Pixmap(pdf_document, xref)
                    
                    if pix.n - pix.alpha < 4:  # GRAY or RGB
                        img_data = {
                            'page': page_num + 1,
                            'index': img_index,
                            'xref': xref,
                            'width': pix.width,
                            'height': pix.height,
                            'colorspace': pix.colorspace,
                            'alpha': pix.alpha
                        }
                        
                        # Always store the image object for processing
                        # Convert PyMuPDF Pixmap to PIL Image for consistency
                        try:
                            import io
                            from PIL import Image
                            img_bytes = pix.tobytes("png")
                            img_data['image_object'] = Image.open(io.BytesIO(img_bytes))
                        except ImportError:
                            # If PIL is not available, store raw bytes
                            img_data['image_data'] = pix.tobytes("png")
                        
                        if output_dir:
                            img_name = f"page_{page_num + 1}_img_{img_index}.png"
                            img_path = output_dir / img_name
                            pix.save(str(img_path))
                            img_data['saved_path'] = str(img_path)
                        
                        images.append(img_data)
                    
                    pix = None
            
            pdf_document.close()
        
        except Exception as e:
            logger.error(f"Error extracting images: {e}")
            raise
        
        return images
    
    def is_pdf_searchable(self, file_path: Union[str, Path]) -> bool:
        """
        Check if a PDF contains searchable text.
        
        Args:
            file_path: Path to the PDF file
        
        Returns:
            True if PDF contains searchable text, False otherwise
        """
        file_path = Path(file_path)
        
        try:
            text = self.read_pdf_text(file_path)
            # Consider PDF searchable if it has more than just whitespace
            return len(text.strip()) > 0
        except Exception:
            return False
    
    def get_pdf_info(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Get comprehensive information about a PDF file.
        
        Args:
            file_path: Path to the PDF file
        
        Returns:
            Dictionary with PDF information including metadata, page count, etc.
        """
        file_path = Path(file_path)
        info = {
            'file_path': str(file_path),
            'file_size_bytes': file_path.stat().st_size if file_path.exists() else 0,
            'is_searchable': False,
            'available_methods': []
        }
        
        # Check which extraction methods are available
        for method, available in self.available_libraries.items():
            if available:
                info['available_methods'].append(method)
        
        try:
            # Get metadata
            metadata = self.get_pdf_metadata(file_path)
            info.update(metadata)
            
            # Check if searchable
            info['is_searchable'] = self.is_pdf_searchable(file_path)
            
        except Exception as e:
            info['error'] = str(e)
        
        return info


# Convenience functions for direct use
def read_pdf(file_path: Union[str, Path], method: str = 'auto') -> str:
    """
    Convenience function to read text from a PDF file.
    
    Args:
        file_path: Path to the PDF file
        method: Method to use ('auto', 'pypdf2', 'pdfplumber', 'pymupdf')
    
    Returns:
        Extracted text as a string
    """
    pdf_utils = PDFUtilities()
    return pdf_utils.read_pdf_text(file_path, method)


def get_pdf_pages(file_path: Union[str, Path], method: str = 'auto') -> List[str]:
    """
    Convenience function to get text from each page separately.
    
    Args:
        file_path: Path to the PDF file
        method: Method to use for extraction
    
    Returns:
        List of strings, each containing text from one page
    """
    pdf_utils = PDFUtilities()
    return pdf_utils.extract_text_by_page(file_path, method)


def get_pdf_metadata(file_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Convenience function to get PDF metadata.
    
    Args:
        file_path: Path to the PDF file
    
    Returns:
        Dictionary containing PDF metadata
    """
    pdf_utils = PDFUtilities()
    return pdf_utils.get_pdf_metadata(file_path)


def extract_pdf_images(file_path: Union[str, Path], 
                      output_dir: Optional[Union[str, Path]] = None) -> List[Dict[str, Any]]:
    """
    Convenience function to extract images from PDF.
    
    Args:
        file_path: Path to the PDF file
        output_dir: Directory to save images (optional)
    
    Returns:
        List of image information dictionaries
    """
    pdf_utils = PDFUtilities()
    return pdf_utils.extract_images(file_path, output_dir)