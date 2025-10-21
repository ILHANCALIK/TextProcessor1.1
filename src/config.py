"""
Configuration management for TextProcessor1.1
Handles loading and validation of configuration settings.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class Config:
    """Configuration manager for TextProcessor."""
    
    _instance = None
    _config: Dict[str, Any] = {}
    
    def __new__(cls):
        """Singleton pattern to ensure one config instance."""
        if cls._instance is None:
            cls._instance = super(Config, cls).__new__(cls)
            cls._instance._load_config()
        return cls._instance
    
    def _load_config(self) -> None:
        """Load configuration from JSON file."""
        config_path = self._get_config_path()
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self._config = json.load(f)
        except FileNotFoundError:
            print(f"⚠️ Config file not found at {config_path}. Using defaults.")
            self._config = self._get_default_config()
        except json.JSONDecodeError as e:
            print(f"❌ Error parsing config file: {e}. Using defaults.")
            self._config = self._get_default_config()
    
    def _get_config_path(self) -> Path:
        """Get the path to the config file."""
        # Try to find config relative to this file
        current_dir = Path(__file__).parent.parent
        config_path = current_dir / 'config' / 'config.json'
        return config_path
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration if file not found."""
        return {
            "general": {
                "default_source_lang": "auto",
                "default_target_lang": "en",
                "output_directory": "output",
                "log_directory": "logs"
            },
            "ocr": {
                "default_languages": ["tur", "eng"],
                "preprocessing_enabled": True,
                "tesseract_psm": 4,
                "tesseract_oem": 3,
                "fallback_psm": 6,
                "dpi": 300
            },
            "text_processing": {
                "enable_spellcheck": True,
                "rebuild_paragraphs": True,
                "process_sanskrit": True,
                "enable_greek_processing": True,
                "normalize_unicode": True
            },
            "translation": {
                "chunk_size": 4500,
                "preserve_sanskrit_terms": True,
                "add_term_explanations": True
            },
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "max_file_size_mb": 10,
                "backup_count": 5
            },
            "performance": {
                "enable_progress_bars": True,
                "batch_processing_enabled": True,
                "max_workers": 4
            }
        }
    
    def get(self, section: str, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.
        
        Args:
            section: Configuration section (e.g., 'general', 'ocr')
            key: Configuration key within the section
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        try:
            return self._config[section][key]
        except KeyError:
            return default
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """Get an entire configuration section."""
        return self._config.get(section, {})
    
    def set(self, section: str, key: str, value: Any) -> None:
        """
        Set a configuration value (runtime only, doesn't save to file).
        
        Args:
            section: Configuration section
            key: Configuration key
            value: Value to set
        """
        if section not in self._config:
            self._config[section] = {}
        self._config[section][key] = value
    
    def save(self, path: Optional[Path] = None) -> None:
        """
        Save current configuration to file.
        
        Args:
            path: Optional custom path to save to
        """
        save_path = path or self._get_config_path()
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(self._config, f, indent=2, ensure_ascii=False)
    
    def reload(self) -> None:
        """Reload configuration from file."""
        self._load_config()


# Global config instance
config = Config()
