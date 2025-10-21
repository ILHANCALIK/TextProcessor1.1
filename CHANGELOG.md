# Changelog

All notable changes to TextProcessor will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2025-10-21

### Added
- **Configuration System**: JSON-based configuration with `config/config.json` and `src/config.py`
- **Logging Framework**: Professional logging with file rotation and configurable levels
- **CLI Arguments**: Full argparse implementation replacing interactive input prompts
- **Batch Processing**: Ability to process multiple files in one command
- **Progress Tracking**: tqdm progress bars for long-running operations
- **Base Processor Class**: Abstract base class for all processor types
- **Unit Tests**: pytest-based test suite for core functionality
- **Type Hints**: Added type annotations throughout codebase
- **Error Handling**: Comprehensive try-except blocks with meaningful error messages
- **Project Structure**: Organized package structure with proper `__init__.py` files

### Changed
- **Refactored Processors**: Merged `SanskritProcessor` and `TransliterationProcessor` into unified `TransliterationProcessor`
- **Code Organization**: Split functionality into modular processors package
- **Logging**: Replaced print statements with proper logging framework
- **Configuration**: Moved hard-coded values to configuration file
- **Documentation**: Enhanced docstrings and inline documentation
- **Error Messages**: More informative and actionable error messages

### Improved
- **Code Quality**: Eliminated code duplication (DRY principle)
- **Maintainability**: Better separation of concerns
- **Testability**: Added unit tests and test infrastructure
- **Usability**: CLI interface for better automation support
- **Performance**: Batch processing with optional progress tracking
- **Flexibility**: Runtime configuration without code changes

### Fixed
- **Import Issues**: Proper package structure resolves import problems
- **Error Handling**: Graceful degradation when optional libraries not available
- **Unicode Handling**: Consistent NFC normalization throughout

## [1.0.0] - Original Version

### Features (from original TextProcessor)
- OCR processing with Tesseract
- PDF, DOCX, and TXT file support
- Sanskrit IAST and Ancient Greek OCR correction
- Text cleaning and spell checking
- Paragraph reconstruction
- Multi-language translation
- Document saving in multiple formats

### Known Issues (addressed in v1.1.0)
- Interactive prompts not suitable for automation
- Duplicated code between SanskritProcessor and TransliterationProcessor
- Hard-coded configuration values
- Limited error handling
- No logging framework
- No batch processing support
- No unit tests

---

## Migration Guide: 1.0.0 → 1.1.0

### Breaking Changes
None - v1.1.0 maintains backward compatibility while adding new features.

### New Features to Adopt

1. **Use CLI Arguments Instead of Interactive Prompts**:
   ```bash
   # Old (v1.0): python main.py
   # Then answer prompts...
   
   # New (v1.1):
   python main.py input.pdf --ocr --translate --source-lang tr --target-lang en
   ```

2. **Enable Batch Processing**:
   ```bash
   python main.py *.pdf --batch --output-dir ./processed
   ```

3. **Customize via Configuration**:
   - Edit `config/config.json` instead of modifying code
   - Override settings with CLI arguments

4. **Use Logging**:
   - Check `logs/` directory for detailed processing logs
   - Adjust log level with `--log-level DEBUG`

### Recommended Updates
- Install new dependencies: `pip install -r requirements.txt`
- Review and customize `config/config.json` for your needs
- Use CLI arguments for automation scripts
- Enable batch processing for multiple files
