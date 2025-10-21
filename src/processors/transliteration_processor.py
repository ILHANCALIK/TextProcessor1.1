"""
Enhanced transliteration processor for TextProcessor1.1
Handles Sanskrit (IAST) and Ancient Greek text processing.
Consolidates functionality from the original SanskritProcessor and TransliterationProcessor.
"""

import re
import unicodedata
from typing import Optional

from .base_processor import BaseProcessor

try:
    from indic_transliteration import sanscript
    from indic_transliteration.sanscript import transliterate
    SANSKRIT_AVAILABLE = True
except ImportError:
    SANSKRIT_AVAILABLE = False


class TransliterationProcessor(BaseProcessor):
    """
    Handles detection and transliteration of Sanskrit (IAST) and Ancient Greek text.
    Corrects OCR errors in transliterated text.
    """
    
    def __init__(self):
        """Initialize the transliteration processor."""
        super().__init__()
        
        if not SANSKRIT_AVAILABLE:
            self.log_warning(
                "indic-transliteration not installed. Sanskrit transliteration schemes disabled. "
                "Install with: pip install indic-transliteration"
            )
        
        # Pre-compile regex patterns for performance
        self._iast_patterns = [
            re.compile(r'[āīūṛṝḷḹēōṃḥṅñṭḍṇśṣ]'),
            re.compile(r'[ĀĪŪṚṜḶḸĒŌṂḤṄÑṬḌṆŚṢ]'),
            re.compile(r'\b(dharma|karma|yoga|mantra|sūtra|śāstra|purāṇa|vedānta|brahman|ātman|mokṣa)\b', re.IGNORECASE),
            re.compile(r'[\u0905-\u0939]'),
            re.compile(r'\br̥'),
            re.compile(r'\bl̥'),
        ]
        
        self._greek_patterns = [
            re.compile(r'[ᾱᾰῡῠῑῐ]'),
            re.compile(r'[ἀἁἂἃἄἅἆἇὰάᾶ]'),
            re.compile(r'[ἐἑἒἓἔἕὲέ]'),
            re.compile(r'[ἠἡἢἣἤἥἦἧὴήῆ]'),
            re.compile(r'[ἰἱἲἳἴἵἶἷὶίῖ]'),
            re.compile(r'[ὀὁὂὃὄὅὸό]'),
            re.compile(r'[ὐὑὒὓὔὕὖὗὺύῦ]'),
            re.compile(r'[ὠὡὢὣὤὥὦὧὼώῶ]'),
            re.compile(r'[ῥῤ]'),
            re.compile(r'\b(logos|theos|psyche|polis|philosophia|sophia|episteme|techne|arete|eudaimonia)\b', re.IGNORECASE),
            re.compile(r'[\u1F00-\u1FFF]'),
        ]
    
    def process(self, text: str) -> str:
        """
        Process text with transliteration corrections.
        
        Args:
            text: Input text to process
            
        Returns:
            Processed text with corrections applied
        """
        return self.process_transliterated_text(text)
    
    def detect_sanskrit_text(self, text: str) -> bool:
        """
        Detect if text contains Sanskrit IAST transliterations or Devanagari.
        
        Args:
            text: Text to analyze
            
        Returns:
            True if Sanskrit content detected, False otherwise
        """
        # Check for common Sanskrit words that may have OCR errors
        common_sanskrit_words = ['Bhurloka', 'Bhuvarloka', 'Svarloka', 'loka']
        for word in common_sanskrit_words:
            if word in text:
                return True
        
        # Check for IAST diacritics
        for pattern in self._iast_patterns:
            if pattern.search(text):
                return True
        return False
    
    def detect_ancient_greek_text(self, text: str) -> bool:
        """
        Detect if text contains Ancient Greek transliterations or OCR errors from Greek.
        
        Args:
            text: Text to analyze
            
        Returns:
            True if Greek content detected, False otherwise
        """
        # Check for malformed Greek OCR patterns first
        bad_greek_patterns = [
            'Iv irpd^eL',
            'Stom^di€1',
            'Suj/a/xej',
            'irpd^eL',
            '^eL',
            'Stom^',
        ]
        
        # Check for bad OCR patterns using literal string search
        for pattern in bad_greek_patterns:
            if pattern in text:
                return True
        
        # Then check for proper Greek characters
        for pattern in self._greek_patterns:
            if pattern.search(text):
                return True
        return False
    
    def transliterate_sanskrit(
        self, 
        text: str, 
        source_scheme: str = 'hk', 
        target_scheme: str = 'iast'
    ) -> str:
        """
        Transliterate Sanskrit text between different schemes.
        
        Args:
            text: Text to transliterate
            source_scheme: Source transliteration scheme (e.g., 'hk', 'iast', 'devanagari')
            target_scheme: Target transliteration scheme
            
        Returns:
            Transliterated text or original if library not available
        """
        if not SANSKRIT_AVAILABLE:
            self.log_warning("Sanskrit transliteration library not available")
            return text
        
        scheme_map = {
            'hk': sanscript.HK,
            'harvard_kyoto': sanscript.HK,
            'iast': sanscript.IAST,
            'devanagari': sanscript.DEVANAGARI,
            'itrans': sanscript.ITRANS,
            'slp1': sanscript.SLP1,
        }
        
        source = scheme_map.get(source_scheme.lower(), sanscript.HK)
        target = scheme_map.get(target_scheme.lower(), sanscript.IAST)
        
        try:
            return transliterate(text, source, target)
        except Exception as e:
            self.log_error(f"Error during Sanskrit transliteration: {e}", exc_info=True)
            return text
    
    def correct_iast_ocr_errors(self, text: str) -> str:
        """
        Correct common OCR errors in IAST Sanskrit transliteration.
        
        Args:
            text: Text with potential OCR errors
            
        Returns:
            Text with corrections applied
        """
        # Common OCR misreadings of IAST diacritics
        ocr_corrections = {
            # Specific Sanskrit words commonly misread
            'Bhurloka': 'Bhūrloka',
            'Bhuvarloka': 'Bhuvarloka',
            'Svarloka': 'Svarloka',
            
            # Macrons often misread
            r'a\s*-': 'ā',
            r'i\s*-': 'ī',
            r'u\s*-': 'ū',
            r'A\s*-': 'Ā',
            r'I\s*-': 'Ī',
            r'U\s*-': 'Ū',
            
            # Underdots often misread as periods or commas
            r't\.': 'ṭ',
            r'd\.': 'ḍ',
            r'n\.': 'ṇ',
            r's\.': 'ṣ',
            r'r\.': 'ṛ',
            r'l\.': 'ḷ',
            r'm\.': 'ṃ',
            r'h\.': 'ḥ',
            r'g\.': 'ṅ',
            
            # Acute accents and other marks
            r"s'": 'ś',
            r's\'': 'ś',
            r'c\'': 'ć',
            r'n\'': 'ń',
            
            # Specific Sanskrit words that are commonly misread
            r'\bsu\.tra\b': 'sūtra',
            r'\bs\.ankara\b': 'śaṅkara',
            r'\bGi\.ta\b': 'Gītā',
            r'\bkr\.s\.na\b': 'kṛṣṇa',
            r'\bA-yur-veda\b': 'Āyurveda',
            r'\bpra-n\.a\b': 'prāṇa',
            r'\bsa\.mskr\.ta\b': 'saṃskṛta',
            
            # Common character confusions
            r'rn': 'ṛn',
            r'ri(?=[aeiou])': 'ṛi',
            r'\br(?=[^aeiou])': 'ṛ',
            
            # Visarga corrections
            r'h:': 'ḥ',
            r'h;': 'ḥ',
            
            # Anusvara corrections
            r'm;': 'ṃ',
            r'm:': 'ṃ',
            
            # Fix spacing issues with macrons
            r'([aiuAIU])\s*-\s*([a-zA-Z])': r'\1\2',
        }
        
        corrected_text = text
        
        # Separate literal patterns (simple strings) from regex patterns (contain special chars like \s, \., etc)
        literal_patterns = []
        regex_patterns = []
        
        for pattern, replacement in ocr_corrections.items():
            # If pattern contains regex special sequences, it's a regex
            if '\\' in pattern or pattern.startswith('(?') or pattern.endswith('(?'):
                regex_patterns.append((pattern, replacement))
            else:
                literal_patterns.append((pattern, replacement))
        
        # Sort literal patterns by length (longest first)
        literal_patterns.sort(key=lambda x: len(x[0]), reverse=True)
        
        # Apply literal patterns first (longest to shortest)
        for pattern, replacement in literal_patterns:
            corrected_text = corrected_text.replace(pattern, replacement)
        
        # Clean up OCR artifacts after IAST replacements
        # Remove non-IAST junk characters that follow IAST text
        corrected_text = re.sub(
            r'([āīūṛṝḷḹēōṃḥṅñṭḍṇśṣĀĪŪṚṜḶḸĒŌṂḤṄÑṬḌṆŚṢa-zA-Z]+)([^\u0100-\u017F\u1E00-\u1EFF\u0020-\u007E\sa-zA-Z]+)',
            r'\1 ',
            corrected_text
        )
        
        # Then apply regex patterns
        for pattern, replacement in regex_patterns:
            try:
                corrected_text = re.sub(pattern, replacement, corrected_text, flags=re.IGNORECASE)
            except Exception as e:
                self.log_error(f"Error applying IAST correction pattern '{pattern}': {e}")
        
        return corrected_text
    
    def correct_greek_ocr_errors(self, text: str) -> str:
        """
        Correct common OCR errors in Ancient Greek transliteration.
        
        Args:
            text: Text with potential OCR errors
            
        Returns:
            Text with corrections applied
        """
        # Common OCR misreadings of Greek diacritics and characters
        greek_corrections = {
            # Specific problematic OCR patterns first (use literal strings, not regex)
            # IMPORTANT: Order matters - longer patterns must come before shorter ones
            'Iv irpd^eL': 'ἐν πράξει',
            "Stom^di€1ī €1' Suj/a/xej": 'ἐν δυνάμει συμβαίνει',  # Full corrupted phrase
            "Stom^di€1ī €1'": 'ἐν δυνάμει',  # Partial phrase with trailing garbage
            'Stom^di€1': 'ἐν δυνάμει',  # Base pattern
            'Stom^di': 'ἐν δυνάμει',  # Variation without €1
            'Stom^d': 'ἐν δυνάμει',   # Even shorter variation
            'Suj/a/xej': 'συμβαίνει',
            'irpd^eL': 'πράξει',
            '^eL': 'ει',  # Partial bad pattern
            
            # Breathing marks often misread
            r"h'": 'ἁ',
            r"'h": 'ἁ',
            r"a'": 'ἀ',
            r"e'": 'ἐ',
            
            # Accents often misread
            r'a`': 'ὰ',
            r'e`': 'ὲ',
            r'o`': 'ὸ',
            
            # Circumflex often misread
            r'a\^': 'ᾶ',
            r'e\^': 'ῆ',
            r'i\^': 'ῖ',
            r'o\^': 'ῶ',
            r'u\^': 'ῦ',
            
            # Macrons and breves
            r'a-': 'ᾱ',
            r'i-': 'ῑ',
            r'u-': 'ῡ',
            
            # Subscript iota often missed
            r'ai(?=\s|$)': 'ᾳ',
            r'ei(?=\s|$)': 'ῃ',
            r'oi(?=\s|$)': 'ῳ',
        }
        
        corrected_text = text
        
        # Sort patterns by length (longest first) to avoid partial matches
        # Separate literal patterns from regex patterns
        literal_patterns = [(p, r) for p, r in greek_corrections.items() if '^' in p or '/' in p or '€' in p]
        regex_patterns = [(p, r) for p, r in greek_corrections.items() if p not in [lp for lp, _ in literal_patterns]]
        
        # Sort literal patterns by length (longest first)
        literal_patterns.sort(key=lambda x: len(x[0]), reverse=True)
        
        # Apply literal patterns first (longest to shortest)
        for pattern, replacement in literal_patterns:
            corrected_text = corrected_text.replace(pattern, replacement)
        
        # Clean up OCR artifacts: Remove non-Greek garbage characters that follow Greek text
        # This handles cases where partial replacements leave trailing OCR errors like "ἐν δυνάμειī €1'"
        # First pass: Remove completely non-Greek/non-ASCII characters after Greek text
        corrected_text = re.sub(
            r'([\u0370-\u03FF\u1F00-\u1FFF]+)([^\u0370-\u03FF\u1F00-\u1FFF\u0020-\u007E\s]+)',
            r'\1 ',
            corrected_text
        )
        # Second pass: Remove specific OCR artifact patterns like "€1'" that mix symbols with digits/punctuation
        corrected_text = re.sub(
            r'([\u0370-\u03FF\u1F00-\u1FFF]+)\s*[€¢£¥][0-9\'\"\^]+\s*',
            r'\1 ',
            corrected_text
        )
        
        # Then apply regex patterns
        for pattern, replacement in regex_patterns:
            try:
                corrected_text = re.sub(pattern, replacement, corrected_text, flags=re.IGNORECASE)
            except Exception as e:
                self.log_error(f"Error applying Greek correction pattern '{pattern}': {e}")
        
        return corrected_text
    
    def normalize_unicode_text(self, text: str) -> str:
        """
        Normalize Unicode to ensure consistent representation of diacritics.
        
        Args:
            text: Text to normalize
            
        Returns:
            Normalized text in NFC form
        """
        return unicodedata.normalize('NFC', text)
    
    def process_transliterated_text(self, text: str) -> str:
        """
        Main method to process and correct transliterated Sanskrit and Greek text.
        
        Args:
            text: Raw text with potential transliteration issues
            
        Returns:
            Processed and corrected text
        """
        # Normalize Unicode first
        text = self.normalize_unicode_text(text)
        
        # Apply corrections based on detected content
        if self.detect_sanskrit_text(text):
            self.log_info("Detected Sanskrit IAST - applying corrections")
            text = self.correct_iast_ocr_errors(text)
        
        if self.detect_ancient_greek_text(text):
            self.log_info("Detected Ancient Greek - applying corrections")
            text = self.correct_greek_ocr_errors(text)
        
        return text
    
    def enhance_sanskrit_in_translation(self, text: str) -> str:
        """
        Preserves Sanskrit terms and adds explanations for translation.
        
        Args:
            text: Text to enhance
            
        Returns:
            Text with Sanskrit terms preserved and explained
        """
        sanskrit_terms = {
            'dharma': 'dharma (righteous duty, natural law)',
            'karma': 'karma (action, law of cause and effect)',
            'yoga': 'yoga (union, spiritual practice)',
            'mantra': 'mantra (sacred sound, incantation)',
            'sutra': 'sūtra (thread, aphoristic text)',
            'sūtra': 'sūtra (thread, aphoristic text)',
            'shastra': 'śāstra (scripture, treatise)',
            'śāstra': 'śāstra (scripture, treatise)',
            'moksha': 'mokṣa (liberation, release)',
            'mokṣa': 'mokṣa (liberation, release)',
            'brahman': 'brahman (ultimate reality)',
            'atman': 'ātman (self, soul)',
            'ātman': 'ātman (self, soul)',
            'vedanta': 'vedānta (end of Vedas, philosophy)',
            'vedānta': 'vedānta (end of Vedas, philosophy)',
            'purana': 'purāṇa (ancient stories)',
            'purāṇa': 'purāṇa (ancient stories)',
        }
        
        enhanced_text = text
        for term, explanation in sanskrit_terms.items():
            pattern = r'\b' + re.escape(term) + r'\b'
            try:
                enhanced_text = re.sub(pattern, explanation, enhanced_text, flags=re.IGNORECASE)
            except Exception as e:
                self.log_error(f"Error enhancing Sanskrit term '{term}': {e}")
        
        return enhanced_text
