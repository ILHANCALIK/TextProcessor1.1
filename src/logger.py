"""
Logging configuration for TextProcessor1.1
Provides structured logging with file rotation and console output.
"""

import logging
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from .config import config


class LoggerSetup:
    """Setup and manage application logging."""
    
    _loggers = {}
    
    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        """
        Get or create a logger with the specified name.
        
        Args:
            name: Logger name (typically __name__ from calling module)
            
        Returns:
            Configured logger instance
        """
        if name in cls._loggers:
            return cls._loggers[name]
        
        logger = logging.getLogger(name)
        
        # Avoid duplicate handlers
        if logger.handlers:
            return logger
        
        # Get log level from config
        log_level_str = config.get('logging', 'level', 'INFO')
        log_level = getattr(logging, log_level_str.upper(), logging.INFO)
        logger.setLevel(log_level)
        
        # Create formatters
        log_format = config.get('logging', 'format', 
                                '%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        formatter = logging.Formatter(log_format)
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(log_level)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # File handler with rotation
        log_dir = cls._get_log_directory()
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_file = log_dir / f"textprocessor_{datetime.now().strftime('%Y%m%d')}.log"
        
        max_bytes = config.get('logging', 'max_file_size_mb', 10) * 1024 * 1024
        backup_count = config.get('logging', 'backup_count', 5)
        
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        cls._loggers[name] = logger
        return logger
    
    @staticmethod
    def _get_log_directory() -> Path:
        """Get the log directory path."""
        # Try to find log directory relative to project root
        current_dir = Path(__file__).parent.parent
        log_dir_name = config.get('general', 'log_directory', 'logs')
        return current_dir / log_dir_name
    
    @classmethod
    def set_level(cls, level: str) -> None:
        """
        Set log level for all existing loggers.
        
        Args:
            level: Log level string (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        log_level = getattr(logging, level.upper(), logging.INFO)
        for logger in cls._loggers.values():
            logger.setLevel(log_level)
            for handler in logger.handlers:
                handler.setLevel(log_level)


# Convenience function for getting logger
def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger instance.
    
    Args:
        name: Logger name (use __name__ from calling module)
        
    Returns:
        Logger instance
    """
    return LoggerSetup.get_logger(name)
