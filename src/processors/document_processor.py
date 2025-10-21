"""
Main document processor for TextProcessor1.1
Orchestrates all processing steps with improved architecture.
"""

import re
import textwrap
from pathlib import Path
from typing import List, Optional, Tuple

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from pypdf import PdfReader
    PYPDF_AVAILABLE = True
except ImportError:
    try:
        from PyPDF2 import PdfReader
        PYPDF_AVAILABLE = True
    except ImportError:
        PYPDF_AVAILABLE = False

try:
    from deep_translator import GoogleTranslator
    TRANSLATOR_AVAILABLE = True
except ImportError:
    TRANSLATOR_AVAILABLE = False

from .base_processor import BaseProcessor
from .ocr_processor import OCRProcessor
from .text_cleaner import TextCleaner
from .transliteration_processor import TransliterationProcessor
from ..config import config


class DocumentProcessor(BaseProcessor):
    """
    Main class to process documents (DOCX, TXT, PDF).
    Orchestrates OCR, cleaning, transliteration, and translation.
    """
    
    def __init__(
        self,
        languages: Optional[List[str]] = None,
        enable_spellcheck: Optional[bool] = None,
        rebuild_paragraphs: Optional[bool] = None,
        process_sanskrit: Optional[bool] = None,
        low_memory: Optional[bool] = None
    ):
        """
        Initialize the document processor.
        
        Args:
            languages: OCR language codes
            enable_spellcheck: Enable spell checking (default: from config)
            rebuild_paragraphs: Enable paragraph reconstruction (default: from config)
            process_sanskrit: Enable Sanskrit/Greek processing (default: from config)
            low_memory: Enable low-memory mode (slower but uses less RAM, default: from config)
        """
        super().__init__()
        
        # Initialize sub-processors
        self.ocr_processor = OCRProcessor(languages)
        
        # Map OCR language codes to spell checker language codes
        # Spell checker uses 2-letter codes, OCR uses 3-letter codes
        lang_code = languages[0] if languages else 'en'
        spell_lang_map = {
            'eng': 'en',
            'tur': 'en',  # Turkish not supported by pyspellchecker, use English
            'fra': 'fr',
            'deu': 'de',
            'spa': 'es',
            'por': 'pt',
            'auto': 'en',  # Translation 'auto' detection not applicable to spell checking
        }
        spell_lang = spell_lang_map.get(lang_code, 'en')
        
        # Determine if we should use low-memory mode
        self.low_memory = (
            low_memory
            if low_memory is not None
            else config.get('performance', 'low_memory_mode', False)
        )
        
        # Use lazy loading for spell checker in low-memory mode
        self.text_cleaner = TextCleaner(language=spell_lang, lazy_load=self.low_memory)
        
        self.transliteration_processor = TransliterationProcessor()
        
        # Processing options
        self.enable_spellcheck = (
            enable_spellcheck 
            if enable_spellcheck is not None 
            else config.get('text_processing', 'enable_spellcheck', True)
        )
        self.rebuild_paragraphs = (
            rebuild_paragraphs 
            if rebuild_paragraphs is not None 
            else config.get('text_processing', 'rebuild_paragraphs', True)
        )
        self.process_sanskrit = (
            process_sanskrit 
            if process_sanskrit is not None 
            else config.get('text_processing', 'process_sanskrit', True)
        )
        
        # Check required libraries
        if not DOCX_AVAILABLE:
            self.log_warning("python-docx not installed. DOCX support disabled.")
        if not PYPDF_AVAILABLE:
            self.log_warning("pypdf not installed. PDF text extraction disabled.")
        if not TRANSLATOR_AVAILABLE:
            self.log_warning("deep-translator not installed. Translation disabled.")
    
    def process(self, file_path: str, **kwargs) -> str:
        """
        Process a document file.
        
        Args:
            file_path: Path to document
            **kwargs: Additional processing options
            
        Returns:
            Processed text
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.pdf':
            use_ocr = kwargs.get('use_ocr', True)
            return self.process_pdf(file_path, use_ocr=use_ocr)
        elif file_ext == '.docx':
            return self.process_docx(file_path)
        elif file_ext == '.txt':
            return self.process_txt(file_path)
        else:
            self.log_error(f"Unsupported file type: {file_ext}")
            return ""
    
    def process_pdf(self, pdf_path: str, use_ocr: bool = False) -> str:
        """
        Process a PDF file.
        
        Args:
            pdf_path: Path to PDF file
            use_ocr: Whether to use OCR or text extraction
            
        Returns:
            Extracted text
        """
        self.log_info(f"Processing PDF: {pdf_path} (OCR: {use_ocr}, low_memory: {self.low_memory})")
        
        if use_ocr:
            return self.ocr_processor.ocr_pdf(pdf_path, low_memory=self.low_memory)
        else:
            if not PYPDF_AVAILABLE:
                self.log_error("pypdf not available. Cannot extract PDF text.")
                return ""
            
            try:
                with open(pdf_path, 'rb') as f:
                    reader = PdfReader(f)
                    text = ""
                    for i, page in enumerate(reader.pages):
                        self.log_debug(f"Extracting text from page {i + 1}")
                        text += page.extract_text()
                    
                    self.log_info("PDF text extraction completed")
                    return text
            except Exception as e:
                self.log_error(f"Error extracting PDF text: {e}. Consider using OCR.", exc_info=True)
                return ""
    
    def process_docx(self, docx_path: str) -> str:
        """
        Process a DOCX file.
        
        Args:
            docx_path: Path to DOCX file
            
        Returns:
            Extracted text
        """
        if not DOCX_AVAILABLE:
            self.log_error("python-docx not available. Cannot process DOCX.")
            return ""
        
        self.log_info(f"Processing DOCX: {docx_path}")
        
        try:
            doc = Document(docx_path)
            text = "\n".join([p.text for p in doc.paragraphs])
            self.log_info("DOCX processing completed")
            return text
        except Exception as e:
            self.log_error(f"Error processing DOCX: {e}", exc_info=True)
            return ""
    
    def process_txt(self, txt_path: str) -> str:
        """
        Process a TXT file.
        
        Args:
            txt_path: Path to TXT file
            
        Returns:
            File contents
        """
        self.log_info(f"Processing TXT: {txt_path}")
        
        try:
            with open(txt_path, 'r', encoding='utf-8') as f:
                text = f.read()
            self.log_info("TXT processing completed")
            return text
        except Exception as e:
            self.log_error(f"Error processing TXT: {e}", exc_info=True)
            return ""
    
    def post_process_text(
        self,
        raw_text: str,
        enable_spellcheck: Optional[bool] = None,
        rebuild_paragraphs: Optional[bool] = None,
        process_sanskrit: Optional[bool] = None
    ) -> str:
        """
        Post-process extracted text.
        
        Args:
            raw_text: Raw extracted text
            enable_spellcheck: Override instance setting
            rebuild_paragraphs: Override instance setting
            process_sanskrit: Override instance setting
            
        Returns:
            Post-processed text
        """
        self.log_info("Post-processing text")
        
        # Use instance defaults if not overridden
        spellcheck = enable_spellcheck if enable_spellcheck is not None else self.enable_spellcheck
        paragraphs = rebuild_paragraphs if rebuild_paragraphs is not None else self.rebuild_paragraphs
        sanskrit = process_sanskrit if process_sanskrit is not None else self.process_sanskrit
        
        text = raw_text
        
        # Apply transliteration corrections first
        if sanskrit:
            text = self.transliteration_processor.process_transliterated_text(text)
        
        # Clean and spell check
        if spellcheck:
            text = self.text_cleaner.clean_text_with_spellcheck(text)
        else:
            text = self.text_cleaner.clean_text_basic(text)
        
        # Rebuild paragraphs
        if paragraphs:
            text = self.smart_paragraph_reconstruction(text)
        
        self.log_info("Post-processing completed")
        return text
    
    def smart_paragraph_reconstruction(self, text: str) -> str:
        """
        Intelligently reconstruct paragraphs from OCR text.
        
        Args:
            text: Text with potentially broken paragraphs
            
        Returns:
            Text with reconstructed paragraphs
        """
        self.log_debug("Reconstructing paragraphs")
        
        try:
            lines = text.split('\n')
            paragraphs = []
            current_paragraph = []
            
            for i, line in enumerate(lines):
                line = line.strip()
                
                # Empty line marks paragraph boundary
                if not line:
                    if current_paragraph:
                        paragraphs.append(' '.join(current_paragraph))
                        current_paragraph = []
                    continue
                
                # Check if line should start new paragraph
                should_start_new = False
                if (re.match(r'^(Chapter|CHAPTER|I{1,3}V?|IV|V|VI{0,3}|IX|X{1,3}|[0-9]+\.?\s|[0-9]+$)', line) or
                    line.startswith('- ') or 
                    line.startswith('"') or 
                    line.startswith('â€œ') or
                    line.startswith('Bu bölüm') or 
                    line.startswith('Bu kısım') or 
                    line.startswith('The ') or 
                    line.startswith('Further,')):
                    should_start_new = True
                
                if should_start_new and current_paragraph:
                    paragraphs.append(' '.join(current_paragraph))
                    current_paragraph = []
                
                current_paragraph.append(line)
            
            # Add final paragraph
            if current_paragraph:
                paragraphs.append(' '.join(current_paragraph))
            
            return '\n\n'.join(paragraphs)
        except Exception as e:
            self.log_error(f"Error reconstructing paragraphs: {e}", exc_info=True)
            return text
    
    def translate_text(
        self,
        text: str,
        source_lang: str = 'auto',
        target_lang: str = 'en'
    ) -> str:
        """
        Translate text using Google Translator.
        
        Args:
            text: Text to translate
            source_lang: Source language code
            target_lang: Target language code
            
        Returns:
            Translated text
        """
        if not TRANSLATOR_AVAILABLE:
            self.log_error("deep-translator not available. Cannot translate.")
            return text
        
        self.log_info(f"Translating from {source_lang} to {target_lang}")
        
        # Enhance Sanskrit terms before translation
        if self.transliteration_processor.detect_sanskrit_text(text):
            text = self.transliteration_processor.enhance_sanskrit_in_translation(text)
        
        # Split into chunks to avoid API limits
        chunk_size = config.get('translation', 'chunk_size', 4500)
        chunks = textwrap.wrap(text, chunk_size, break_long_words=False)
        
        translated_chunks = []
        for i, chunk in enumerate(chunks):
            self.log_debug(f"Translating chunk {i + 1}/{len(chunks)}")
            try:
                translated = GoogleTranslator(
                    source=source_lang,
                    target=target_lang
                ).translate(chunk)
                translated_chunks.append(translated)
            except Exception as e:
                self.log_error(f"Error translating chunk {i + 1}: {e}", exc_info=True)
                translated_chunks.append(chunk)
        
        self.log_info("Translation completed")
        return '\n\n'.join(translated_chunks)
    
    def save_as_txt(self, output_path: str, text: str) -> None:
        """
        Save text to a TXT file.
        
        Args:
            output_path: Output file path
            text: Text to save
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(text)
            self.log_info(f"Text saved to {output_path}")
        except Exception as e:
            self.log_error(f"Error saving TXT file: {e}", exc_info=True)
    
    def save_as_docx(self, output_path: str, text: str) -> None:
        """
        Save text to a DOCX file.
        
        Args:
            output_path: Output file path
            text: Text to save
        """
        if not DOCX_AVAILABLE:
            self.log_error("python-docx not available. Cannot save DOCX.")
            return
        
        try:
            doc = Document()
            for paragraph in text.split('\n\n'):
                doc.add_paragraph(paragraph)
            doc.save(output_path)
            self.log_info(f"Document saved to {output_path}")
        except Exception as e:
            self.log_error(f"Error saving DOCX file: {e}", exc_info=True)
