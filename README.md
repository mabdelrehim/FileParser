# File Parser

File parser tool that supports upploading files and classifying them into

`invoice` `marketplace_listing_screenshot` `chat_screenshot` `website_screenshot` `other`

And depending on the classification it extracts the relavent info for that classification

For example: 

chat_screenshot --> extracts messages
website_screenshot --> extracts_url
marketplace_listing_screenshot --> extracts product name, product price
invoice --> extracts total amount paid, VAT, company information

## Implementation Plan

### Progress

x --> completed
o --> partially completed

- [x] Initial project setup
- [x] Core file parsing logic
- [o] Prompt design and llm calls
- [ ] Output postprocessing
- [ ] Input / output validation for
  - [ ] Safety
  - [ ] Correctness
  - [ ] Robustness
- [ ] UI/UX using Streamlit

### Impelemtation Details

File parsing

Files can either be pdf, png, and jpeg

For PDF files
Text and images (PIL format) are extracted

For png and jpeg files
image is extracted as PIL image
Basic OCR is applied (language has to be specified to english)

The OCR step is a quick extra step to help since the vision LLM can do the task without its output

After files are extracted they are saved in a dict object containing the following info

```python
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
```

Then Two prompts are constructed: classification and extraction

## Features

- **Multi-format support**: PDF, JPEG, and PNG files
- **Text extraction**: Advanced text extraction from PDFs and OCR for images
- **Image extraction**: Extract embedded images from PDF documents
- **Metadata extraction**: Comprehensive metadata extraction from all supported formats

## Installation

### Prerequisites

- Python 3.10 or higher
- Tesseract OCR engine (for image text extraction)

### Install Tesseract OCR

**macOS:**
```bash
brew install tesseract
```

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:**
Download from [GitHub releases](https://github.com/UB-Mannheim/tesseract/wiki)

### Install the Package

1. Clone or download this repository
2. Navigate to the project directory
3. Install in development mode:

```bash
pip install -e .
```

## Usage

### Command Line Options

```bash
python -m file_parser [files...] [options]
```

## Output Format

The tool outputs structured information for each processed file:

```
📄 Processing: invoice.pdf
  ✅ Success: read content from invoice.pdf
📄 {'file_path': 'invoice.pdf', 'file_name': 'invoice.pdf', 'file_type': 'pdf', 'file_size': 45678}
  📋 Text content: [extracted text content]
  🖼️  Images extracted: 2
```

## Supported File Types

- **PDF** (.pdf): Text extraction, image extraction, metadata
- **JPEG** (.jpg, .jpeg): OCR text extraction, metadata, image loading
- **PNG** (.png): OCR text extraction, metadata, image loading

## Dependencies

Core dependencies (automatically installed):
- `PyPDF2>=3.0.0` - PDF text extraction
- `pdfplumber>=0.9.0` - Advanced PDF processing
- `PyMuPDF>=1.23.0` - PDF image extraction
- `Pillow>=10.0.0` - Image processing
- `pytesseract>=0.3.10` - OCR functionality
- `openai>=1.0.0` - AI-powered classification (optional)
- `pydantic>=2.0.0` - Data validation and serialization
- `PyYAML>=6.0.0` - YAML configuration file support

External dependency:
- `tesseract` - OCR engine (must be installed separately)

## Development

For development, install with dev dependencies:

```bash
pip install -e ".[dev]"
```

This includes testing and linting tools:
- pytest
- black (code formatting)
- isort (import sorting)
- flake8 (linting)

