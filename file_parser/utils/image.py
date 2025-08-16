"""
Image utility functions for reading and extracting content from image files.

This module provides utilities to handle JPEG and PNG files, including
text extraction using OCR and image metadata retrieval.
"""

import io
import logging
from pathlib import Path
from typing import Dict, List, Optional, Union, Tuple, Any
import warnings

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore")

try:
    from PIL import Image, ExifTags
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False

try:
    import pytesseract
    PYTESSERACT_AVAILABLE = True
    # Check if tesseract binary is available
    try:
        pytesseract.get_tesseract_version()
        TESSERACT_BINARY_AVAILABLE = True
    except pytesseract.TesseractNotFoundError:
        TESSERACT_BINARY_AVAILABLE = False
except ImportError:
    PYTESSERACT_AVAILABLE = False
    TESSERACT_BINARY_AVAILABLE = False

# Set up logging
logger = logging.getLogger(__name__)


class ImageUtilities:
    """A comprehensive image utility class for reading and extracting content from image files."""
    
    def __init__(self):
        """Initialize ImageUtilities and check for available libraries."""
        self.available_libraries = {
            'pillow': PILLOW_AVAILABLE,
            'pytesseract': PYTESSERACT_AVAILABLE,
            'tesseract_binary': TESSERACT_BINARY_AVAILABLE
        }
        
        if not PILLOW_AVAILABLE:
            raise ImportError(
                "Pillow is required for image processing. Please install it with: pip install Pillow"
            )
    
    def check_dependencies(self) -> Dict[str, bool]:
        """Check which image libraries are available."""
        return self.available_libraries.copy()
    
    def read_image(self, file_path: Union[str, Path]) -> Image.Image:
        """
        Load an image file using Pillow.
        
        Args:
            file_path: Path to the image file
        
        Returns:
            PIL Image object
        
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file is not a valid image
        """
        if not PILLOW_AVAILABLE:
            raise ImportError("Pillow is not installed")
        
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Image file not found: {file_path}")
        
        try:
            image = Image.open(file_path)
            return image
        except Exception as e:
            logger.error(f"Error loading image: {e}")
            raise ValueError(f"Invalid image file: {file_path}")
    
    def extract_text_from_image(self, file_path: Union[str, Path], 
                               language: str = 'eng',
                               config: str = '') -> str:
        """
        Extract text from an image using OCR (Optical Character Recognition).
        
        Args:
            file_path: Path to the image file
            language: Language for OCR (default: 'eng' for English)
            config: Additional tesseract configuration
        
        Returns:
            Extracted text as a string (empty string if OCR fails)
        
        Raises:
            ImportError: If pytesseract is not installed
            FileNotFoundError: If the file doesn't exist
        """
        if not PYTESSERACT_AVAILABLE or not TESSERACT_BINARY_AVAILABLE:
            if not PYTESSERACT_AVAILABLE:
                logger.warning("pytesseract library not available. OCR functionality disabled.")
            elif not TESSERACT_BINARY_AVAILABLE:
                logger.warning(
                    "Tesseract OCR engine not found. Please install tesseract-ocr:\n"
                    "  macOS: brew install tesseract\n"
                    "  Ubuntu/Debian: sudo apt-get install tesseract-ocr\n"
                    "  Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki"
                )
            return ""
        
        image = self.read_image(file_path)
        
        try:
            # Convert to RGB if necessary (for PNG with transparency)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            text = pytesseract.image_to_string(image, lang=language, config=config)
            return text.strip()
        except pytesseract.TesseractNotFoundError:
            logger.warning(
                "Tesseract OCR engine not found. Please install tesseract-ocr:\n"
                "  macOS: brew install tesseract\n"
                "  Ubuntu/Debian: sudo apt-get install tesseract-ocr\n"
                "  Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki"
            )
            return ""
        except Exception as e:
            logger.warning(f"OCR extraction failed: {e}")
            return ""
    
    def get_image_metadata(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Extract metadata from an image file.
        
        Args:
            file_path: Path to the image file
        
        Returns:
            Dictionary containing image metadata
        """
        file_path = Path(file_path)
        metadata = {
            'file_path': str(file_path),
            'file_size_bytes': file_path.stat().st_size if file_path.exists() else 0,
        }
        
        try:
            image = self.read_image(file_path)
            
            # Basic image information
            metadata.update({
                'format': image.format,
                'mode': image.mode,
                'width': image.width,
                'height': image.height,
                'size': image.size,
                'has_transparency': image.mode in ('RGBA', 'LA') or 'transparency' in image.info
            })
            
            # EXIF data (mainly for JPEG files)
            if hasattr(image, '_getexif') and image._getexif() is not None:
                exif_data = {}
                exif = image._getexif()
                
                for tag_id, value in exif.items():
                    tag = ExifTags.TAGS.get(tag_id, tag_id)
                    exif_data[tag] = value
                
                metadata['exif'] = exif_data
            
            # Additional image info
            if image.info:
                metadata['info'] = image.info
        
        except Exception as e:
            logger.error(f"Error extracting image metadata: {e}")
            metadata['error'] = str(e)
        
        return metadata
    
    def get_image_info(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Get comprehensive information about an image file.
        
        Args:
            file_path: Path to the image file
        
        Returns:
            Dictionary with image information including metadata, dimensions, etc.
        """
        file_path = Path(file_path)
        info = {
            'file_path': str(file_path),
            'file_size_bytes': file_path.stat().st_size if file_path.exists() else 0,
            'file_extension': file_path.suffix.lower(),
            'ocr_available': PYTESSERACT_AVAILABLE,
            'available_libraries': self.available_libraries.copy()
        }
        
        try:
            # Get metadata
            metadata = self.get_image_metadata(file_path)
            info.update(metadata)
            
            # Try to extract text if OCR is available
            if PYTESSERACT_AVAILABLE and TESSERACT_BINARY_AVAILABLE:
                try:
                    text = self.extract_text_from_image(file_path)
                    info['has_text'] = len(text.strip()) > 0
                    info['text_length'] = len(text)
                except Exception:
                    info['has_text'] = False
                    info['text_length'] = 0
            else:
                info['has_text'] = None  # OCR not available
                info['text_length'] = None
            
        except Exception as e:
            info['error'] = str(e)
        
        return info
    
    def convert_image(self, file_path: Union[str, Path], 
                     output_path: Union[str, Path],
                     format: str = 'PNG',
                     **kwargs) -> None:
        """
        Convert an image to a different format.
        
        Args:
            file_path: Path to the input image file
            output_path: Path for the output image file
            format: Output format (PNG, JPEG, etc.)
            **kwargs: Additional arguments for image save
        """
        image = self.read_image(file_path)
        
        # Handle format-specific conversions
        if format.upper() == 'JPEG' and image.mode in ('RGBA', 'LA'):
            # Convert to RGB for JPEG (no transparency support)
            image = image.convert('RGB')
        
        image.save(output_path, format=format, **kwargs)
    
    def resize_image(self, file_path: Union[str, Path],
                    output_path: Union[str, Path],
                    size: Tuple[int, int],
                    resample: int = Image.Resampling.LANCZOS) -> None:
        """
        Resize an image to the specified dimensions.
        
        Args:
            file_path: Path to the input image file
            output_path: Path for the output image file
            size: Target size as (width, height)
            resample: Resampling algorithm
        """
        image = self.read_image(file_path)
        resized_image = image.resize(size, resample)
        resized_image.save(output_path)
    
    def enhance_image_for_ocr(self, file_path: Union[str, Path],
                             output_path: Optional[Union[str, Path]] = None) -> Image.Image:
        """
        Enhance an image for better OCR results.
        
        Args:
            file_path: Path to the input image file
            output_path: Optional path to save the enhanced image
        
        Returns:
            Enhanced PIL Image object
        """
        from PIL import ImageEnhance, ImageFilter
        
        image = self.read_image(file_path)
        
        # Convert to grayscale
        if image.mode != 'L':
            image = image.convert('L')
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(2.0)
        
        # Enhance sharpness
        enhancer = ImageEnhance.Sharpness(image)
        image = enhancer.enhance(2.0)
        
        # Apply a slight blur to reduce noise
        image = image.filter(ImageFilter.MedianFilter(size=3))
        
        if output_path:
            image.save(output_path)
        
        return image


# Convenience functions for direct use
def read_image(file_path: Union[str, Path]) -> Image.Image:
    """
    Convenience function to load an image file.
    
    Args:
        file_path: Path to the image file
    
    Returns:
        PIL Image object
    """
    image_utils = ImageUtilities()
    return image_utils.read_image(file_path)


def extract_text_from_image(file_path: Union[str, Path], 
                           language: str = 'eng') -> str:
    """
    Convenience function to extract text from an image using OCR.
    
    Args:
        file_path: Path to the image file
        language: Language for OCR
    
    Returns:
        Extracted text as a string
    """
    image_utils = ImageUtilities()
    return image_utils.extract_text_from_image(file_path, language)


def get_image_metadata(file_path: Union[str, Path]) -> Dict[str, Any]:
    """
    Convenience function to get image metadata.
    
    Args:
        file_path: Path to the image file
    
    Returns:
        Dictionary containing image metadata
    """
    image_utils = ImageUtilities()
    return image_utils.get_image_metadata(file_path)
