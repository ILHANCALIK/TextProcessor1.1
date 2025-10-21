# Quick Start Guide - TextProcessor1.1

Get started with TextProcessor1.1 in 5 minutes!

## Step 1: Installation (2 minutes)

### Install Python Dependencies
```powershell
cd c:\u\Python\TextProcessor1.1
pip install -r requirements.txt
```

### Install External Tools
1. **Tesseract OCR**: Download and install from [here](https://github.com/tesseract-ocr/tesseract)
   - Add to PATH during installation
   - Or manually add: `C:\Program Files\Tesseract-OCR` to PATH

2. **Poppler** (for PDF to image): Download from [here](https://github.com/oschwartz10612/poppler-windows/releases)
   - Extract to `C:\poppler`
   - Add `C:\poppler\Library\bin` to PATH

## Step 2: Verify Installation (1 minute)

Test that everything works:
```powershell
python -c "import pytesseract, pdf2image, cv2; print('✓ All libraries installed')"
```

## Step 3: Basic Usage (2 minutes)

### Process a Text File
```powershell
# Create a test file
echo "This is a test document with some text." > test.txt

# Process it
python main.py test.txt

# Check output
type output\test_processed.txt
```

### Process a PDF (without OCR)
```powershell
python main.py document.pdf --output result.txt
```

### Process a PDF with OCR
```powershell
python main.py scanned.pdf --ocr
```

## Common Use Cases

### 1. Translate a Document
```powershell
python main.py turkish_doc.pdf --translate --source-lang tr --target-lang en
```

### 2. Clean OCR Text
```powershell
python main.py messy_ocr.txt --output clean.txt
```

### 3. Process Multiple Files
```powershell
python main.py file1.pdf file2.docx file3.txt --batch
```

### 4. Process Sanskrit Text
```powershell
# Sanskrit processing is enabled by default
python main.py sanskrit_text.pdf --ocr
```

### 5. Save as DOCX
```powershell
python main.py input.txt --format docx --output result.docx
```

## Configuration

Edit `config/config.json` to change defaults:

```json
{
  "text_processing": {
    "enable_spellcheck": true,      // Change to false to disable
    "rebuild_paragraphs": true,     // Paragraph reconstruction
    "process_sanskrit": true        // Sanskrit/Greek processing
  }
}
```

## Troubleshooting

### "OCR libraries not installed"
- Install: `pip install pytesseract pillow pdf2image`
- Install Tesseract and Poppler (see Step 1)

### "Spell checker not available"
- Install: `pip install pyspellchecker`

### "deep-translator not available"
- Install: `pip install deep-translator`

### "No module named 'src'"
- Make sure you're in the TextProcessor1.1 directory
- Run: `cd c:\u\Python\TextProcessor1.1`

## Getting Help

### View all options
```powershell
python main.py --help
```

### Enable debug logging
```powershell
python main.py input.pdf --log-level DEBUG
```

### Check logs
```powershell
type logs\textprocessor_20251021.log
```

## Next Steps

1. Read the full [README.md](README.md) for detailed documentation
2. Check [IMPROVEMENTS.md](IMPROVEMENTS.md) to see what's new in v1.1
3. Review [CHANGELOG.md](CHANGELOG.md) for version history
4. Customize `config/config.json` for your needs
5. Run tests: `pytest tests/ -v`

## Example Workflow

Complete workflow for processing scanned academic PDFs:

```powershell
# 1. Process with OCR and Sanskrit support
python main.py ancient_text.pdf --ocr

# 2. Translate to English
python main.py ancient_text_processed.txt --translate --target-lang en

# 3. Save as DOCX
python main.py ancient_text_processed.txt --format docx

# Or do it all at once:
python main.py ancient_text.pdf --ocr --translate --target-lang en --format docx
```

## Batch Processing Example

Process all PDFs in a folder:

```powershell
# Process all PDFs with OCR and translation
python main.py *.pdf --batch --ocr --translate --source-lang tr --target-lang en --output-dir translated/

# Check results
dir translated\
```

---

**You're ready to go!** 🚀

For questions or issues, check the logs in `logs/` directory.
