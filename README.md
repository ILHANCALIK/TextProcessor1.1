# TextProcessor1.1

Enhanced document processing tool with OCR, transliteration, and translation capabilities.

## Overview

TextProcessor1.1 is a completely refactored and enhanced version of the original TextProcessor, built with professional software engineering practices. It provides comprehensive document processing capabilities including:

- **OCR Processing**: Advanced image preprocessing and text extraction from PDFs
- **Transliteration**: Sanskrit (IAST) and Ancient Greek text detection and OCR error correction
- **Text Cleaning**: Intelligent spell checking and paragraph reconstruction
- **Translation**: Multi-language translation with Sanskrit term preservation
- **Batch Processing**: Process multiple files efficiently
- **Configuration Management**: Flexible JSON-based configuration
- **Logging**: Comprehensive logging with file rotation
- **CLI Interface**: Full command-line argument support for automation

## Key Improvements Over Original

### Architecture Enhancements
- **Modular Design**: Separated concerns with base processor class and specialized processors
- **Configuration System**: Centralized JSON configuration with runtime overrides
- **Logging Framework**: Professional logging with file rotation and configurable levels
- **Error Handling**: Comprehensive try-except blocks with meaningful error messages

### Feature Additions
- **CLI Arguments**: Full argparse implementation replacing interactive prompts
- **Batch Processing**: Process multiple files in one command
- **Progress Tracking**: tqdm progress bars for long operations
- **Unit Tests**: pytest-based test suite for core functionality
- **Better Code Organization**: Clear package structure with __init__ files

### Code Quality Improvements
- **DRY Principle**: Eliminated duplication between SanskritProcessor and TransliterationProcessor
- **Type Hints**: Added type annotations for better code clarity
- **Documentation**: Comprehensive docstrings for all classes and methods
- **Configurability**: Runtime configuration without code changes

## Installation

1. **Clone or download the project**:
   ```bash
   cd c:\u\Python\TextProcessor1.1
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install external dependencies**:
   - **Tesseract OCR**: [Download here](https://github.com/tesseract-ocr/tesseract)
   - **Poppler** (for PDF): [Download here](https://github.com/oschwartz10612/poppler-windows/releases)

## Quick Start

### Basic Usage

Process a single file:
```bash
python main.py input.pdf
```

Process with OCR:
```bash
python main.py input.pdf --ocr
```

Process and translate:
```bash
python main.py input.pdf --translate --source-lang tr --target-lang en
```

### Batch Processing

Process multiple files:
```bash
python main.py file1.pdf file2.docx file3.txt --batch
```

Custom output directory:
```bash
python main.py *.pdf --batch --output-dir ./processed_files
```

### Advanced Options

Full processing pipeline:
```bash
python main.py input.pdf \
  --ocr \
  --translate \
  --source-lang tr \
  --target-lang en \
  --format docx \
  --output result.docx
```

Disable specific features:
```bash
python main.py input.txt \
  --no-spellcheck \
  --no-paragraphs \
  --no-sanskrit
```

## Command-Line Arguments

### Input/Output
- `input_files`: One or more input files to process
- `--output, -o`: Custom output file path
- `--format`: Output format (txt or docx, default: txt)
- `--output-dir`: Output directory for batch processing

### Processing Options
- `--ocr`: Use OCR for PDF processing
- `--no-spellcheck`: Disable spell checking
- `--no-paragraphs`: Disable paragraph reconstruction
- `--no-sanskrit`: Disable Sanskrit/Greek processing

### Translation
- `--translate`: Enable translation
- `--source-lang`: Source language code (default: auto)
- `--target-lang`: Target language code (default: en)

### Batch & Performance
- `--batch`: Enable batch processing mode
- `--low-memory`: Enable low-memory mode (good for large PDFs 100+ pages)

### Logging
- `--log-level`: Set logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `--quiet, -q`: Suppress console output

### Configuration
- `--config`: Path to custom config file

## Configuration

The application uses `config/config.json` for default settings. You can modify this file to change default behavior:

```json
{
  "general": {
    "default_source_lang": "auto",
    "default_target_lang": "en",
    "output_directory": "output"
  },
  "ocr": {
    "default_languages": ["tur", "eng"],
    "preprocessing_enabled": true,
    "tesseract_psm": 4
  },
  "text_processing": {
    "enable_spellcheck": true,
    "rebuild_paragraphs": true,
    "process_sanskrit": true
  }
}
```

## Project Structure

```
TextProcessor1.1/
├── main.py                 # CLI entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── CHANGELOG.md           # Version history
├── config/
│   └── config.json        # Configuration file
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration manager
│   ├── logger.py          # Logging setup
│   └── processors/
│       ├── __init__.py
│       ├── base_processor.py            # Base class
│       ├── document_processor.py        # Main orchestrator
│       ├── ocr_processor.py             # OCR handling
│       ├── text_cleaner.py              # Text cleaning
│       └── transliteration_processor.py # Sanskrit/Greek
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_transliteration_processor.py
│   └── test_text_cleaner.py
├── logs/                   # Log files (created at runtime)
└── output/                 # Processed files (created at runtime)
```

## Features in Detail

### OCR Processing
- Advanced image preprocessing (deskewing, denoising, thresholding)
- Multiple Tesseract PSM modes with fallback
- Configurable language support
- Page-by-page processing with progress tracking

### Sanskrit & Greek Processing
- Automatic detection of IAST and Ancient Greek transliterations
- Common OCR error corrections (macrons, underdots, breathing marks)
- Unicode normalization (NFC)
- Term preservation in translations with explanations

### Text Cleaning
- Whitespace and line ending normalization
- OCR error correction dictionary
- Intelligent spell checking (preserves proper nouns and special terms)
- Paragraph reconstruction with pattern recognition

### Logging
- File-based logging with rotation
- Configurable log levels
- Separate console and file output
- Date-stamped log files

## Testing

Run the test suite:
```bash
pytest tests/ -v
```

Run with coverage:
```bash
pytest tests/ --cov=src --cov-report=html
```

## Examples

### Example 1: Academic Text with Sanskrit
```bash
python main.py sanskrit_text.pdf \
  --ocr \
  --translate \
  --source-lang auto \
  --target-lang en \
  --format docx
```

### Example 2: Batch Processing Turkish Documents
```bash
python main.py docs/*.pdf \
  --batch \
  --translate \
  --source-lang tr \
  --target-lang en \
  --output-dir translated/
```

### Example 3: Simple Text Cleaning
```bash
python main.py messy_ocr.txt \
  --no-translate \
  --format txt
```

## Dependencies

### Required
- python-docx: DOCX file handling
- deep-translator: Translation API
- PyPDF2: PDF text extraction
- pdf2image: PDF to image conversion
- Pillow: Image processing
- pytesseract: OCR wrapper
- opencv-python: Advanced image preprocessing
- pyspellchecker: Spell checking
- indic-transliteration: Sanskrit transliteration
- tqdm: Progress bars

### Optional
- pytest: Testing framework
- black: Code formatting
- flake8: Linting

## Troubleshooting

### OCR Not Working
- Ensure Tesseract is installed and in PATH
- Check Tesseract language data is installed
- Verify Poppler is installed for PDF conversion

### Import Errors
- Run `pip install -r requirements.txt`
- Check Python version (3.7+ recommended)

### Poor OCR Quality
- Try `--ocr` flag to enable advanced preprocessing
- Adjust DPI in config.json
- Check input image quality

### Out of Memory Errors (Large PDFs)
- Use `--low-memory` flag for PDFs with 100+ pages
- This processes one page at a time instead of loading all pages
- Slower but uses 80-90% less RAM
- Example: `python main.py large.pdf --ocr --low-memory`

### Slow Processing
- Disable spell checking: `--no-spellcheck`
- Disable paragraph reconstruction: `--no-paragraphs`
- For batch jobs, process fewer files at once

## Contributing

This project follows Python best practices:
- PEP 8 style guide
- Type hints for function signatures
- Comprehensive docstrings
- Unit tests for core functionality

## License

This project builds upon the original TextProcessor created with Claude Sonnet 4.

## Credits

- Original TextProcessor: Built with Claude Sonnet 4
- TextProcessor1.1: Enhanced version with professional refactoring
- Libraries: Thanks to all open-source contributors

## Version History

See [CHANGELOG.md](CHANGELOG.md) for detailed version history.

---

**TextProcessor1.1** - Professional document processing made simple.
