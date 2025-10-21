"""
Enhanced text cleaner for TextProcessor1.1
Handles text cleaning and spell checking with improved error handling.
"""

import re
from typing import Dict, Optional

from .base_processor import BaseProcessor

try:
    from spellchecker import SpellChecker
    SPELLCHECK_AVAILABLE = True
except ImportError:
    SPELLCHECK_AVAILABLE = False


class TextCleaner(BaseProcessor):
    """
    Cleans raw text, corrects OCR errors, and handles spell checking.
    """
    
    def __init__(self, language: str = 'en', lazy_load: bool = False):
        """
        Initialize the text cleaner.
        
        Args:
            language: Language code for spell checking (e.g., 'en', 'es', 'fr')
                     'auto' is not supported and will default to 'en'
            lazy_load: If True, don't load spell checker until first use (saves ~50-100MB RAM)
        """
        super().__init__()
        
        # Map 'auto' or unsupported languages to 'en' for spell checker
        if language == 'auto' or not language:
            language = 'en'
            
        self.language = language
        self.spell = None
        self._lazy_load = lazy_load
        self._spell_initialized = False
        
        if not lazy_load:
            self._initialize_spell_checker()
        else:
            self.log_debug("Spell checker will be loaded on first use (lazy loading enabled)")
    
    def _initialize_spell_checker(self) -> None:
        """
        Initialize the spell checker (called lazily if lazy_load=True).
        """
        if self._spell_initialized or not SPELLCHECK_AVAILABLE:
            return
        
        try:
            self.spell = SpellChecker(language=self.language)
            self.log_info(f"Spell checker initialized for language: {self.language}")
            self._spell_initialized = True
        except Exception as e:
            self.log_warning(f"Could not initialize spell checker for language '{self.language}': {e}")
            # Try falling back to English
            if self.language != 'en':
                try:
                    self.spell = SpellChecker(language='en')
                    self.log_info("Falling back to English spell checker")
                    self._spell_initialized = True
                except Exception as fallback_e:
                    self.log_error(f"Spell checker initialization failed: {fallback_e}")
                    self.spell = None
            else:
                self.spell = None
    
    def __init__(self, language: str = 'en', lazy_load: bool = False):
        """
        Initialize the text cleaner.
        
        Args:
            language: Language code for spell checking (e.g., 'en', 'es', 'fr')
                     'auto' is not supported and will default to 'en'
            lazy_load: If True, don't load spell checker until first use (saves ~50-100MB RAM)
        """
        super().__init__()
        
        # Map 'auto' or unsupported languages to 'en' for spell checker
        if language == 'auto' or not language:
            language = 'en'
            
        self.language = language
        self.spell = None
        self._lazy_load = lazy_load
        self._spell_initialized = False
        
        if not lazy_load:
            self._initialize_spell_checker()
        else:
            self.log_debug("Spell checker will be loaded on first use (lazy loading enabled)")
        
        # OCR corrections dictionary
        self.ocr_corrections = {
            'simt-': 'simi-', 'simt': 'simi', 'lar te': 'lar to', 'te God': 'to God',
            'Tt is': 'It is', 'ṭherefore': 'Therefore', 'ṣome': 'Some',
            'dis knowledge': 'this knowledge', 'wtion': 'tion', 'defini-': 'defini-',
            'the wtion tion': 'the definition', 'lonk': 'long', '4g,': 'ago,',
            'agent,,': 'agent,', 'Pagers.': 'Pages.', 'lherefore': 'Therefore',
            'self-suflicing': 'self-sufficing', 'tvara': 'Isvara', 't. c.': 'i.e.',
            'cay nations': 'may nations', 'rey about': 'rely about', 'Get.': 'God.',
            'zs,': 'is,', 'īslam': 'Islam', 'de- cidedly': 'decidedly',
            'probibition': 'prohibition', 'im the': 'in the', '1s tied': 'is tied',
            'rittoaopni-': 'ritually-', 'ḥindus': 'Hindus', 'āction': 'Action',
            'āccording': 'According', 'CḥāPṭEṛ': 'Chapter', 'ṣdiikhya': 'Samkhya',
            'āḻBEṛūṇīṣ īṇḍīā': 'Alberuni India',
        }
    
    def process(self, text: str, enable_spellcheck: bool = True) -> str:
        """
        Process text with cleaning and optional spell checking.
        
        Args:
            text: Raw text to clean
            enable_spellcheck: Whether to apply spell checking
            
        Returns:
            Cleaned text
        """
        if enable_spellcheck and self.spell:
            return self.clean_text_with_spellcheck(text)
        else:
            return self.clean_text_basic(text)
    
    def clean_text_basic(self, raw_text: str) -> str:
        """
        Basic text cleaning for whitespace and simple artifacts.
        
        Args:
            raw_text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        try:
            # Normalize line endings
            text = re.sub(r'(\r\n|\n|\r)', '\n', raw_text)
            
            # Normalize whitespace
            text = re.sub(r'[ \t]+', ' ', text)

            # Fix common hyphenation at line breaks (e.g., "exam-\nple" -> "example")
            text = re.sub(r'-(?:\n)\s*', '', text)
            
            self.log_debug("Applied basic text cleaning")
            return text
        except Exception as e:
            self.log_error(f"Error during basic text cleaning: {e}", exc_info=True)
            return raw_text
    
    def clean_text_with_spellcheck(self, raw_text: str) -> str:
        """
        Enhanced text cleaning with spell checking for OCR errors.
        
        Args:
            raw_text: Raw text to clean
            
        Returns:
            Cleaned and spell-checked text
        """
        # Lazy load spell checker if needed
        if self._lazy_load and not self._spell_initialized:
            self._initialize_spell_checker()
        
        if not self.spell:
            self.log_warning("Spell checker not available, using basic cleaning")
            return self.clean_text_basic(raw_text)
        
        try:
            # First apply basic cleaning
            text = self.clean_text_basic(raw_text)
            
            # Apply known OCR corrections
            for error, correction in self.ocr_corrections.items():
                text = text.replace(error, correction)
            
            # Process line by line
            lines = text.split('\n')
            cleaned_lines = []
            
            for line in lines:
                # Skip very short lines and page numbers
                if len(line.strip()) < 3 or re.match(r'^\d+$', line.strip()):
                    if line.strip():
                        cleaned_lines.append(line.strip())
                    continue
                
                # Tokenize into words and non-words
                words = re.findall(r'\b\w+\b|\W+', line)
                corrected_words = []
                
                for word in words:
                    if re.match(r'\b\w+\b', word):
                        corrected_word = self._correct_word(word)
                        corrected_words.append(corrected_word)
                    else:
                        corrected_words.append(word)
                
                corrected_line = ''.join(corrected_words)
                if corrected_line.strip():
                    cleaned_lines.append(corrected_line.strip())
            
            result = '\n'.join(cleaned_lines)
            self.log_debug("Applied spell checking and cleaning")
            return result
        except Exception as e:
            self.log_error(f"Error during spell check cleaning: {e}", exc_info=True)
            return self.clean_text_basic(raw_text)
    
    def _correct_word(self, word: str) -> str:
        """
        Correct a single word using spell checker.
        
        Args:
            word: Word to correct
            
        Returns:
            Corrected word or original if no correction needed
        """
        if not self.spell:
            return word
        
        clean_word = word.lower()
        
        # Skip short words, numbers, proper nouns, and Sanskrit/Greek terms
        if (len(clean_word) < 3 or 
            clean_word.isdigit() or 
            word[0].isupper() or
            any(c in 'āīūṛṝḷḹēōṃḥṅñṭḍṇśṣᾱᾰῡῠῑῐ' for c in clean_word)):
            return word
        
        try:
            # Check if word is in dictionary
            if clean_word not in self.spell:
                candidates = self.spell.candidates(clean_word)
                if candidates:
                    # Choose shortest candidate (likely correct)
                    correction = min(candidates, key=lambda x: len(x))
                    
                    # Only correct if length difference is reasonable
                    if correction != clean_word and len(correction) >= len(clean_word) - 2:
                        # Preserve original case
                        if word.isupper():
                            return correction.upper()
                        elif word.istitle():
                            return correction.title()
                        else:
                            return correction
            
            return word
        except Exception as e:
            self.log_debug(f"Error correcting word '{word}': {e}")
            return word
    
    def add_ocr_correction(self, error: str, correction: str) -> None:
        """
        Add a new OCR correction to the dictionary.
        
        Args:
            error: The error pattern to correct
            correction: The correct replacement
        """
        self.ocr_corrections[error] = correction
        self.log_debug(f"Added OCR correction: '{error}' -> '{correction}'")
    
    def remove_ocr_correction(self, error: str) -> None:
        """
        Remove an OCR correction from the dictionary.
        
        Args:
            error: The error pattern to remove
        """
        if error in self.ocr_corrections:
            del self.ocr_corrections[error]
            self.log_debug(f"Removed OCR correction: '{error}'")
