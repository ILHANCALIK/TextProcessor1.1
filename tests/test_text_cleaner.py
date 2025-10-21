"""
Unit tests for TextCleaner
"""

import pytest
from src.processors.text_cleaner import TextCleaner


class TestTextCleaner:
    """Test cases for text cleaning."""
    
    @pytest.fixture
    def cleaner(self):
        """Create a cleaner instance for tests."""
        return TextCleaner(language='en')
    
    def test_clean_text_basic(self, cleaner):
        """Test basic text cleaning."""
        # Test line ending normalization
        text = "Line 1\r\nLine 2\rLine 3\nLine 4"
        cleaned = cleaner.clean_text_basic(text)
        assert "\r" not in cleaned
        
        # Test whitespace normalization
        text = "Too    many     spaces"
        cleaned = cleaner.clean_text_basic(text)
        assert "  " not in cleaned
    
    def test_add_ocr_correction(self, cleaner):
        """Test adding custom OCR corrections."""
        cleaner.add_ocr_correction("teh", "the")
        assert "teh" in cleaner.ocr_corrections
        assert cleaner.ocr_corrections["teh"] == "the"
    
    def test_remove_ocr_correction(self, cleaner):
        """Test removing OCR corrections."""
        cleaner.add_ocr_correction("test", "corrected")
        cleaner.remove_ocr_correction("test")
        assert "test" not in cleaner.ocr_corrections


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
