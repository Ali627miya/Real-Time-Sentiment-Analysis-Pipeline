# Placeholder for analyse.py
"""
Sentiment Analysis Module using VADER

This module implements sentiment scoring using VADER (Valence Aware Dictionary
and sEntiment Reasoner), specifically designed for social media text.
"""
from typing import List, Dict
import vaderSentiment
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

"#The following 8 lines were adapted from a ChatGPT response to the prompt:[How to set up VADER sentiment analysis with a fallback option in case the library isn't available?]"

# Try to import VADER; if not available, use tiny fallback
try:
    _analyzer = SentimentIntensityAnalyzer()

    def score_text(text: str):
        return _analyzer.polarity_scores(text)   # .polarity method returns dict with keys: neg, neu, pos, compound
except Exception:
    # Fallback simple lexicon_based scorer
    # Define basic positive and negative word lists
    POS = {"good", "great", "excellent", "love", "loved", "nice", "best", "happy", "awesome", "amazing", "like", "liked" }
    NEG = {"bad","terrible","hate","hated","awful","worst","disappoint","disappointed","problem","angry","poor","sad"}

    def score_text(text: str):
        """
        Fall back sentiment analysis using simple word counting
        Args:
            text(str): Input text to analyze
        Returns:
            dict: Basic sentiment scores matching VADER format
        """
        t = text.lower().split()
        pos = sum(1 for w in t if w in POS) # count positive words
        neg = sum(1 for w in t if w in NEG) # count negative words

        total = pos + neg
        if total == 0:
            compound = 0.0    # Compound : Overall sentiment score
        else:
            compound = (pos - neg) / total

        #  Map to VADER-like keys (note: neu here is a placeholder
        neu = max(0, total - pos - neg)
        return {"neg": float(neg), "neu": float(neu), "pos": float(pos), "compound": float(compound)}

def score_records(records: List[Dict], clean_field: str = "clean_text") -> List[Dict]:
    """
    Compute sentiment scores for list of records using VADER.
    
    Processes each record and adds sentiment scores (neg, neu, pos, compound)
    to the record dictionary. If text is missing or empty, scores default to neutral.
    
    Args:
        records: List of records (dictionaries) containing text data
        clean_field: Field name in the record to analyze sentiment on (default: "clean_text")
        
    Returns:
        List[Dict]: Records with added sentiment keys:
            - 'neg': Negative sentiment score (0-1)
            - 'neu': Neutral sentiment score (0-1)
            - 'pos': Positive sentiment score (0-1)
            - 'compound': Overall sentiment score (-1 to 1)
    """
    if not records:
        return []
    
    out = []  # Initialize output list
    empty_text_count = 0
    
    for r in records:
        if not isinstance(r, dict):
            # Skip invalid records
            continue
            
        r2 = dict(r)  # Create a copy

        # Get text from specified field
        text = r2.get(clean_field, '') or ''
        
        # Track empty texts for validation
        if not text or not text.strip():
            empty_text_count += 1

        # Get sentiment scores (handles empty text gracefully)
        try:
            scores = score_text(text)
            # Validate scores are in expected format
            if not isinstance(scores, dict) or 'compound' not in scores:
                # Default to neutral if scores are invalid
                scores = {"neg": 0.0, "neu": 1.0, "pos": 0.0, "compound": 0.0}
        except Exception:
            # Fallback to neutral on any error
            scores = {"neg": 0.0, "neu": 1.0, "pos": 0.0, "compound": 0.0}

        # Add scores to record
        r2.update(scores)

        out.append(r2)
    
    # Log warning if many empty texts (helpful for debugging)
    if empty_text_count > 0 and len(records) > 0:
        empty_percent = (empty_text_count / len(records)) * 100
        if empty_percent > 20:  # Warn if more than 20% empty
            print(f"Warning: {empty_text_count} out of {len(records)} records had empty text ({empty_percent:.1f}%)")
    
    return out
