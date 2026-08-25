# Placeholder for preprocess.py
"""
Text preprocessing module for sentiment analysis pipeline

This module provides comprehensive text preprocessing functionality including
cleaning, tokenization, normalization, and feature extraction.

"""
import re
from typing import List, Dict
import warnings

# Suppress warnings for cleaner output
warnings.filterwarnings("ignore")


def fix_encoding(text) -> str:
    """
    Handle encoding issues in text data.
    Converts bytes to string and handles decoding errors gracefully.
    
    Args:
        text: Input text (str or bytes)
        
    Returns:
        str: Decoded text string, or empty string if decoding fails
    """
    if text is None:
        return ""
    
    try:
        if isinstance(text, bytes):
            decoded_text = text.decode('utf-8', errors='ignore')
        elif isinstance(text, str):
            decoded_text = text
        else:
            # Try to convert other types to string
            decoded_text = str(text)
    except (UnicodeDecodeError, AttributeError):
        decoded_text = ''
    
    return decoded_text

def preprocess_for_vader(text: str) -> str:
    """
    Minimal preprocessing specifically for VADER sentiment analysis.
    Preserves punctuation, capitalization, and emotional cues that VADER needs.
    
    This function:
    - Fixes encoding issues
    - Removes URLs (but keeps text)
    - Removes user mentions (@username)
    - Removes hashtag symbols (#) but keeps words
    - Cleans whitespace
    - PRESERVES: punctuation, capitalization, emoticons, slang, exclamation marks
    
    Args:
        text: Raw text input
        
    Returns:
        str: Cleaned text ready for VADER analysis
    """
    # Step 1: Fix encoding issues
    text = fix_encoding(text)

    # Step 2: Check if we have valid text after encoding fix
    if not text or not isinstance(text, str):
        return ""

    # Step 3: Only remove URLs, user mentions, and clean whitespace
    # PRESERVE punctuation, capitalization, emoticons, slang, emojis

    # Remove URLs (http, https, www)
    cleaned_text = re.sub(r'http\S+|www\.\S+|https\S+', '', text, flags=re.IGNORECASE)

    # Remove user mentions but keep the rest of text
    cleaned_text = re.sub(r'@\w+', '', cleaned_text)

    # Remove hashtag symbol but keep the words (hashtags can carry sentiment)
    cleaned_text = re.sub(r'#(\w+)', r'\1', cleaned_text)

    # Clean extra whitespace but preserve everything else
    # This joins multiple spaces into one, trims start/end
    cleaned_text = ' '.join(cleaned_text.split())

    return cleaned_text.strip()

def preprocess_records(records: List[Dict]) -> List[Dict]:
    """
    Preprocess a list of records with VADER-optimized cleaning.
    
    For each record, if a 'text' field exists, it creates a 'clean_text' field
    with minimal preprocessing that preserves sentiment indicators.
    
    Args:
        records: List of dictionaries, each containing at least a 'text' field
        
    Returns:
        List[Dict]: Same records with added 'clean_text' field
    """
    processed_records = []
    for record in records:
        if not isinstance(record, dict):
            # Skip invalid records
            continue
            
        processed_record = dict(record)  # Create a copy to avoid modifying original
        
        # Process text field if it exists
        if 'text' in record and record['text'] is not None:
            processed_record['clean_text'] = preprocess_for_vader(str(record['text']))
        else:
            # If no text field, create empty clean_text
            processed_record['clean_text'] = ''
        
        processed_records.append(processed_record)
    
    return processed_records
