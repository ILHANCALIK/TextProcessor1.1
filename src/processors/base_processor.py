"""
Base processor class for TextProcessor1.1
Provides common functionality for all processor types.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional

from ..logger import get_logger


class BaseProcessor(ABC):
    """Abstract base class for all processors."""
    
    def __init__(self):
        """Initialize the base processor."""
        self.logger = get_logger(self.__class__.__name__)
    
    @abstractmethod
    def process(self, data: Any) -> Any:
        """
        Process input data.
        
        Args:
            data: Input data to process
            
        Returns:
            Processed output
        """
        pass
    
    def log_info(self, message: str) -> None:
        """Log info message."""
        self.logger.info(message)
    
    def log_warning(self, message: str) -> None:
        """Log warning message."""
        self.logger.warning(message)
    
    def log_error(self, message: str, exc_info: bool = False) -> None:
        """Log error message."""
        self.logger.error(message, exc_info=exc_info)
    
    def log_debug(self, message: str) -> None:
        """Log debug message."""
        self.logger.debug(message)
