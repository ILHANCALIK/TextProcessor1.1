"""
TextProcessor1.1 - Enhanced Document Processing Tool
Main CLI interface with argument parsing and batch processing support.
"""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False

from src.config import config
from src.logger import get_logger
from src.processors import DocumentProcessor


logger = get_logger(__name__)


def parse_arguments() -> argparse.Namespace:
    """
    Parse command-line arguments.
    
    Returns:
        Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description='TextProcessor1.1 - Enhanced Document Processing Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Process single file with defaults
  python main.py input.pdf
  
  # Process with OCR and translation
  python main.py input.pdf --ocr --translate --source-lang tr --target-lang en
  
  # Batch process multiple files
  python main.py file1.pdf file2.docx file3.txt --batch
  
  # Process with custom options
  python main.py input.pdf --no-spellcheck --no-paragraphs --output custom_output.txt
        '''
    )
    
    # Input files
    parser.add_argument(
        'input_files',
        nargs='+',
        help='Input file(s) to process (.docx, .txt, or .pdf)'
    )
    
    # Processing options
    parser.add_argument(
        '--ocr',
        action='store_true',
        help='Use OCR for PDF processing (default: text extraction)'
    )
    
    parser.add_argument(
        '--no-spellcheck',
        action='store_true',
        help='Disable spell checking'
    )
    
    parser.add_argument(
        '--no-paragraphs',
        action='store_true',
        help='Disable paragraph reconstruction'
    )
    
    parser.add_argument(
        '--no-sanskrit',
        action='store_true',
        help='Disable Sanskrit/Greek processing'
    )
    
    # Translation options
    parser.add_argument(
        '--translate',
        action='store_true',
        help='Translate the processed text'
    )
    
    parser.add_argument(
        '--source-lang',
        default='auto',
        help='Source language for translation (default: auto)'
    )
    
    parser.add_argument(
        '--target-lang',
        default='en',
        help='Target language for translation (default: en)'
    )
    
    # Output options
    parser.add_argument(
        '--output',
        '-o',
        help='Output file path (default: input_name_processed.ext)'
    )
    
    parser.add_argument(
        '--format',
        choices=['txt', 'docx'],
        default='txt',
        help='Output format (default: txt)'
    )
    
    parser.add_argument(
        '--output-dir',
        help='Output directory for batch processing (default: ./output)'
    )
    
    # Batch processing
    parser.add_argument(
        '--batch',
        action='store_true',
        help='Enable batch processing mode for multiple files'
    )
    
    # Performance
    parser.add_argument(
        '--low-memory',
        action='store_true',
        help='Enable low-memory mode (slower but uses less RAM, good for large PDFs)'
    )
    
    # Logging
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
        default='INFO',
        help='Logging level (default: INFO)'
    )
    
    parser.add_argument(
        '--quiet',
        '-q',
        action='store_true',
        help='Suppress console output (log to file only)'
    )
    
    # Config
    parser.add_argument(
        '--config',
        help='Path to custom config file'
    )
    
    return parser.parse_args()


def process_single_file(
    file_path: str,
    processor: DocumentProcessor,
    args: argparse.Namespace,
    output_path: Optional[str] = None
) -> bool:
    """
    Process a single file.
    
    Args:
        file_path: Path to input file
        processor: Document processor instance
        args: Command-line arguments
        output_path: Custom output path
        
    Returns:
        True if successful, False otherwise
    """
    try:
        logger.info(f"Processing file: {file_path}")
        
        # Check if file exists
        if not Path(file_path).exists():
            logger.error(f"File not found: {file_path}")
            return False
        
        # Extract raw text
        file_extension = Path(file_path).suffix.lower()
        raw_text = ""
        
        if file_extension == '.pdf':
            raw_text = processor.process_pdf(file_path, use_ocr=args.ocr)
        elif file_extension == '.docx':
            raw_text = processor.process_docx(file_path)
        elif file_extension == '.txt':
            raw_text = processor.process_txt(file_path)
        else:
            logger.error(f"Unsupported file type: {file_extension}")
            return False
        
        if not raw_text:
            logger.error("Could not extract text from document")
            return False
        
        # Post-process
        processed_text = processor.post_process_text(
            raw_text,
            enable_spellcheck=not args.no_spellcheck,
            rebuild_paragraphs=not args.no_paragraphs,
            process_sanskrit=not args.no_sanskrit
        )
        
        # Translate if requested
        if args.translate:
            final_text = processor.translate_text(
                processed_text,
                source_lang=args.source_lang,
                target_lang=args.target_lang
            )
        else:
            final_text = processed_text
        
        # Determine output path
        if output_path is None:
            base_name = Path(file_path).stem
            output_dir = Path(args.output_dir) if args.output_dir else Path('output')
            output_dir.mkdir(parents=True, exist_ok=True)
            output_path = output_dir / f"{base_name}_processed.{args.format}"
        
        # Save output
        if args.format == 'docx':
            processor.save_as_docx(str(output_path), final_text)
        else:
            processor.save_as_txt(str(output_path), final_text)
        
        logger.info(f"Successfully processed: {file_path} -> {output_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error processing {file_path}: {e}", exc_info=True)
        return False


def process_batch(
    file_paths: List[str],
    processor: DocumentProcessor,
    args: argparse.Namespace
) -> None:
    """
    Process multiple files in batch mode.
    
    Args:
        file_paths: List of file paths to process
        processor: Document processor instance
        args: Command-line arguments
    """
    logger.info(f"Starting batch processing of {len(file_paths)} files")
    
    # Determine output directory
    output_dir = Path(args.output_dir) if args.output_dir else Path('output')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Track results
    successful = 0
    failed = 0
    
    # Process each file
    if TQDM_AVAILABLE and not args.quiet:
        file_iterator = tqdm(file_paths, desc="Processing files", unit="file")
    else:
        file_iterator = file_paths
    
    for file_path in file_iterator:
        base_name = Path(file_path).stem
        output_path = output_dir / f"{base_name}_processed.{args.format}"
        
        if process_single_file(file_path, processor, args, str(output_path)):
            successful += 1
        else:
            failed += 1
    
    # Summary
    logger.info(f"Batch processing completed: {successful} successful, {failed} failed")
    print(f"\n{'='*60}")
    print(f"Batch Processing Summary:")
    print(f"  Total files: {len(file_paths)}")
    print(f"  Successful: {successful}")
    print(f"  Failed: {failed}")
    print(f"  Output directory: {output_dir}")
    print(f"{'='*60}")


def main() -> int:
    """
    Main entry point.
    
    Returns:
        Exit code (0 for success, 1 for error)
    """
    # Parse arguments
    args = parse_arguments()
    
    # Setup logging
    if args.log_level:
        from src.logger import LoggerSetup
        LoggerSetup.set_level(args.log_level)
    
    # Load custom config if provided
    if args.config:
        logger.info(f"Loading custom config from: {args.config}")
        # Config loading would be implemented here
    
    # Display header
    if not args.quiet:
        print("=" * 60)
        print("TextProcessor1.1 - Enhanced Document Processing Tool")
        print("=" * 60)
        print()
    
    try:
        # Get OCR languages from config (not translation languages)
        from src.config import config
        ocr_languages = config.get('ocr', 'default_languages', ['eng'])
        
        # Initialize processor with OCR languages, not translation languages
        processor = DocumentProcessor(
            languages=ocr_languages,
            enable_spellcheck=not args.no_spellcheck,
            rebuild_paragraphs=not args.no_paragraphs,
            process_sanskrit=not args.no_sanskrit,
            low_memory=args.low_memory
        )
        
        # Process files
        if args.batch or len(args.input_files) > 1:
            process_batch(args.input_files, processor, args)
        else:
            # Single file processing
            success = process_single_file(
                args.input_files[0],
                processor,
                args,
                args.output
            )
            
            if not success:
                return 1
        
        return 0
        
    except KeyboardInterrupt:
        logger.warning("Processing interrupted by user")
        print("\nProcessing interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"\nFatal error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
