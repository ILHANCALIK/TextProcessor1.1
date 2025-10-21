"""
TextProcessor1.1 Main Package
Enhanced document processing with OCR, transliteration, and translation.
"""

__version__ = '1.1.0'
__author__ = 'TextProcessor Team'

from .config import config
from .logger import get_logger

__all__ = ['config', 'get_logger', '__version__']
