# Placeholder for ingest.py
"""
Data Ingestion Module for Real-Time Sentiment Analysis Pipeline

This module simulates real-time data streaming by reading JSONL files in configurable
chunks. This approach mimics how real-world sentiment analysis systems would process
incoming social media posts, customer reviews, or feedback messages.

The streaming approach allows us to:
- Process large datasets without loading everything into memory
- Simulate real-time processing with configurable delays
- Handle data that arrives continuously (like social media feeds)
- Scale to production environments with proper infrastructure
"""

# Standard library imports
import json
import time
from pathlib import Path
from typing import List, Dict, Generator


"# The following line 26 was adapted from a ChatGPT (GPT-5) response:to the prompt:[Write a Python function that reads a large JSONL file in chunks using a generator and yields lists of parsed JSON objects.]"
def stream_jsonl(file_path: str, chunk_size: int = 10, sleep: float = 0.0) -> Generator[List[Dict], None, None]:
    """
    Stream JSONL data in configured chunks.

    Read a JSONL file in small batches, like turning pages in a book.
    This is perfect for large files because it doesn't load everything into memory.
    We read a few records at a time, process them, then move to the next batch.

    Args:
        file_path: Location of your data file
        chunk_size: How many records to read at once (like pages in a book)
        sleep: Time to wait between batches (to simulate real-time streaming)

    Yields:
        List[Dict]: List of records in each chunk

    Raises:
        FileNotFoundError: If the specified file does not exist.
    """


    # Convert to Path object for better file handling
    file_path = Path(file_path)

    # Make sure that file exist
    if not file_path.exists():
        raise FileNotFoundError(f" Data file not found: {file_path}")

    # Initialize empty chunk to collect records
    # The following loop structure was generated with help from ChatGPT (GPT-5)
    # Prompt: "Show me how to iterate over a JSONL file and yield data in chunks of a given size."
    chunk = []

    # Track statistics
    total_lines = 0
    skipped_lines = 0
    
    # Open the file and process it line by line
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            for line_num, line in enumerate(file, 1):
                total_lines += 1
                # Clean up the line (remove whitespace)
                line = line.strip()

                # Skip empty lines
                if not line:
                    skipped_lines += 1
                    continue

                try:
                    # Convert this line from JSON to a Python Dictionary
                    record = json.loads(line)
                    
                    # Validate that record is a dictionary
                    if not isinstance(record, dict):
                        skipped_lines += 1
                        continue
                    
                    chunk.append(record)

                    # When we have enough records for a chunk, send them out
                    if len(chunk) >= chunk_size:
                        yield chunk
                        chunk = []  # Reset for next chunk

                        # If we want to simulate real-time, wait a bit
                        if sleep > 0:
                            time.sleep(sleep)

                except json.JSONDecodeError as e:
                    # If a line has bad JSON, skip it but let us know
                    skipped_lines += 1
                    # Only print warnings for first few errors to avoid spam
                    if skipped_lines <= 5:
                        print(f"Warning: Skipping malformed JSON on line {line_num}: {e}")
                    continue
                except Exception as e:
                    # Handle any other unexpected errors
                    skipped_lines += 1
                    if skipped_lines <= 5:
                        print(f"Warning: Error processing line {line_num}: {e}")
                    continue

        # Yield any remaining records in the final chunk
        # This ensures we don't lose data if the file doesn't divide evenly
        if chunk:
            yield chunk
            
        # Log summary if we skipped many lines
        if skipped_lines > 0 and total_lines > 0:
            skip_percent = (skipped_lines / total_lines) * 100
            if skip_percent > 10:  # Warn if more than 10% skipped
                print(f"Warning: Skipped {skipped_lines} out of {total_lines} lines ({skip_percent:.1f}%)")
            
    except IOError as e:
        raise FileNotFoundError(f"Cannot read file {file_path}: {e}")
    except Exception as e:
        raise RuntimeError(f"Unexpected error reading file {file_path}: {e}")
