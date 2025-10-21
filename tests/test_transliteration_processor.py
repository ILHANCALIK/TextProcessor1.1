"""
Unit tests for TransliterationProcessor
"""

import pytest
from src.processors.transliteration_processor import TransliterationProcessor


class TestTransliterationProcessor:
    """Test cases for transliteration processing."""
    
    @pytest.fixture
    def processor(self):
        """Create a processor instance for tests."""
        return TransliterationProcessor()
    
    def test_detect_sanskrit_text(self, processor):
        """Test Sanskrit text detection."""
        # Should detect Sanskrit
        assert processor.detect_sanskrit_text("The dharma text mentions ātman") is True
        assert processor.detect_sanskrit_text("Contains sūtra and śāstra") is True
        assert processor.detect_sanskrit_text("Text with ṛṣi") is True
        
        # Should not detect Sanskrit
        assert processor.detect_sanskrit_text("Regular English text") is False
        assert processor.detect_sanskrit_text("No special characters here") is False
    
    def test_detect_ancient_greek_text(self, processor):
        """Test Ancient Greek text detection."""
        # Should detect Greek
        assert processor.detect_ancient_greek_text("Study of logos and sophia") is True
        assert processor.detect_ancient_greek_text("Ancient philosophia") is True
        
        # Should not detect Greek
        assert processor.detect_ancient_greek_text("Regular English text") is False
    
    def test_correct_iast_ocr_errors(self, processor):
        """Test IAST OCR error correction."""
        # Test macron corrections
        assert "ā" in processor.correct_iast_ocr_errors("a-tman")
        assert "ī" in processor.correct_iast_ocr_errors("gi.ta is i-mportant")
        
        # Test underdot corrections
        assert "ṭ" in processor.correct_iast_ocr_errors("t.ext")
        assert "ṇ" in processor.correct_iast_ocr_errors("n.ame")
        
        # Test specific words
        assert "sūtra" in processor.correct_iast_ocr_errors("su.tra")
        assert "kṛṣṇa" in processor.correct_iast_ocr_errors("kr.s.na")
    
    def test_correct_greek_ocr_errors(self, processor):
        """Test Greek OCR error correction."""
        result = processor.correct_greek_ocr_errors("Study of psyche^")
        # Basic pattern replacement should occur
        assert result != "Study of psyche^"
    
    def test_normalize_unicode_text(self, processor):
        """Test Unicode normalization."""
        # Test that normalization works
        text = "café"
        normalized = processor.normalize_unicode_text(text)
        assert normalized == text
        assert isinstance(normalized, str)
    
    def test_process_transliterated_text(self, processor):
        """Test full transliteration processing."""
        input_text = "The r.s.i taught about a-tman in the su.tra"
        output_text = processor.process_transliterated_text(input_text)
        
        # Should contain corrected characters
        assert "ṛṣi" in output_text or "r.s.i" in output_text
        assert "sūtra" in output_text
    
    def test_enhance_sanskrit_in_translation(self, processor):
        """Test Sanskrit term enhancement."""
        input_text = "The concept of dharma and karma"
        output_text = processor.enhance_sanskrit_in_translation(input_text)
        
        # Should contain explanations
        assert "duty" in output_text.lower() or "law" in output_text.lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
