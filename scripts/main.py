# Placeholder for main.py
"""
Main orchestrator for the real-time sentiment pipeline.

1. Ingest: Read customer feedback in batches (like turning pages in a book)
2. Clean: Prepare text for analysis while keeping emotional cues
3. Analyze: Detect positive/negative feelings in the text
4. Visualize: Create charts to understand the results

You can run this two ways:
- Click "Run" in your IDE (uses sensible defaults)
- Use command line: python main.py --input data/feedback.jsonl
"""

# Import standard library modules
import os
import sys
import time
import json
import logging
import argparse
from pathlib import Path
import pandas as pd

# Import custom modules
from ingest import stream_jsonl
from preprocess import preprocess_records
from analyse import score_records
from visualise import plot_compound_hist, plot_time_roll

# The following configuration section was adapted from a ChatGPT response to:
#"How to set up a Python script that works with both CLI arguments and IDE run button?"

# --- Where to find things by default ---
# These paths work whether you run from command line or click "Run" in your IDE
script_dir = os.path.dirname(os.path.abspath(__file__))

# Default file locations - you can change these if you want
DEFAULT_INPUT = os.path.join(script_dir, '../data/sample_stream_large.jsonl')
DEFAULT_OUTPUT = os.path.join(script_dir, '../output/results_large.csv')
DEFAULT_PLOTS = os.path.join(script_dir, '../output/plots')
DEFAULT_LOG = os.path.join(script_dir, '../output/pipeline.log')

# How many records to process at once (like pages in a book)
DEFAULT_CHUNK_SIZE = 10
# Time to wait between batches (0 = full speed, 1.0 = 1 second pause)
DEFAULT_SLEEP = 0.0

def configure_logging(log_path: str) -> None:
    """
    Set up logging so we can see what's happening
    Logs go to both a file and the console so you can follow along
    """

    Path(os.path.dirname(log_path)).mkdir(parents=True, exist_ok=True)  # Make sure the log directory exists
    logging.getLogger().handlers.clear()  # Clear any existing handlers to avoid duplicate messages
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)s | %(message)s',
        handlers=[
            logging.FileHandler(log_path),  # Save to file for later review
            logging.StreamHandler(sys.stdout)  # Also show in console
        ]
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description='Real-Time Sentiment Pipeline (runs with defaults if no args provided)'
    )
    parser.add_argument('--input', default=DEFAULT_INPUT, help='Path to input JSONL file')
    parser.add_argument('--output', default=DEFAULT_OUTPUT, help='Path to output CSV file')
    parser.add_argument('--plots', default=DEFAULT_PLOTS, help='Directory to save plots')
    parser.add_argument('--log', default=DEFAULT_LOG, help='Path to log file')
    parser.add_argument('--chunk-size', type=int, default=DEFAULT_CHUNK_SIZE, help='Records per chunk')
    parser.add_argument('--sleep', type=float, default=DEFAULT_SLEEP, help='Seconds to sleep between chunks')
    parser.add_argument('--config', help='Optional JSON config file to override these settings')
    return parser.parse_args()


def load_config_if_any(args: argparse.Namespace) -> dict:
    cfg = {
        'input': args.input,
        'output': args.output,
        'plots': args.plots,
        'log': args.log,
        'chunk_size': args.chunk_size,
        'sleep': args.sleep,
    }
    # If a config file was specified, try to load it
    if args.config:
        try:
            with open(args.config, 'r', encoding='utf-8') as f:
                file_cfg = json.load(f)
            cfg.update({
                k: file_cfg.get(k, v)
                for k, v in cfg.items()
            })
        except Exception as e:
            print(f"WARNING: Failed to load config file '{args.config}': {e}. Using defaults/CLI values.")
    return cfg


def validate_config(cfg: dict) -> None:
    """
    Make sure the settings make sense before we start processing.
    Validates input file existence, chunk size, and sleep parameters.
    """
    errors = []
    
    # Check input file
    input_path = Path(cfg['input'])
    if not input_path.exists():
        errors.append(f"Input file not found: {cfg['input']}")
    elif not input_path.is_file():
        errors.append(f"Input path is not a file: {cfg['input']}")
    
    # Validate chunk size
    if not isinstance(cfg['chunk_size'], int) or cfg['chunk_size'] < 1:
        errors.append(f"chunk_size must be a positive integer (got {cfg['chunk_size']})")
    elif cfg['chunk_size'] > 10000:
        errors.append(f"chunk_size is very large ({cfg['chunk_size']}), this may cause memory issues")
    
    # Validate sleep time
    if cfg['sleep'] is None or cfg['sleep'] < 0:
        errors.append(f"sleep must be zero or positive (got {cfg['sleep']})")
    
    # Check output directory can be created
    output_dir = Path(cfg['output']).parent
    if not output_dir.exists():
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            errors.append(f"Cannot create output directory {output_dir}: {e}")
    
    if errors:
        for e in errors:
            if 'logging' in globals():
                logging.error(e)
            print(f"ERROR: {e}")
        sys.exit(2)


def run_pipeline_human(cfg: dict) -> int:
    """
    The main pipeline - this is where the magic happens!
    We process data in batches to handle large files efficiently.
    """
    configure_logging(cfg['log'])

    logging.info(f"Starting pipeline - Input: {cfg['input']}, Output: {cfg['output']}, Plots: {cfg['plots']}, Chunk: {cfg['chunk_size']}, Sleep: {cfg['sleep']}s")

    # Ensure output dirs
    Path(cfg['plots']).mkdir(parents=True, exist_ok=True)
    Path(Path(cfg['output']).parent).mkdir(parents=True, exist_ok=True)

    total_records = 0
    t0 = time.perf_counter()
    t_ingest = 0.0
    t_pre = 0.0
    t_an = 0.0

    results = []

    try:
        for chunk in stream_jsonl(cfg['input'], chunk_size=cfg['chunk_size'], sleep=cfg['sleep']):
            c_start = time.perf_counter()
            chunk_len = len(chunk)
            total_records += chunk_len
            logging.info(f"Chunk received: {chunk_len} records (total so far: {total_records})")
            t_ingest += time.perf_counter() - c_start

            p_start = time.perf_counter()
            cleaned = preprocess_records(chunk)
            t_pre += time.perf_counter() - p_start

            a_start = time.perf_counter()
            scored = score_records(cleaned)
            t_an += time.perf_counter() - a_start

            results.extend(scored)

        if not results:
            logging.warning('No results produced from input')
            print('No results produced. Please check input content.')
            return 1

        df = pd.DataFrame(results)
        
        # Calculate summary statistics for logging
        if 'compound' in df.columns:
            mean_sentiment = df['compound'].mean()
            median_sentiment = df['compound'].median()
            positive_count = len(df[df['compound'] > 0.05])
            negative_count = len(df[df['compound'] < -0.05])
            neutral_count = len(df[(df['compound'] >= -0.05) & (df['compound'] <= 0.05)])
            
            logging.info(f"Sentiment Summary: Mean={mean_sentiment:.3f}, Median={median_sentiment:.3f}")
            logging.info(f"Sentiment Distribution: Positive={positive_count}, Negative={negative_count}, Neutral={neutral_count}")
        
        df.to_csv(cfg['output'], index=False)
        logging.info(f"Saved {len(df)} rows to CSV: {cfg['output']}")
        print(f"Results saved to: {cfg['output']} ({len(df)} records)")

        # Generate visualizations with error handling
        try:
            plot_compound_hist(df, str(Path(cfg['plots']) / 'compound_hist.png'))
            logging.info("Histogram plot created successfully")
        except Exception as e:
            logging.warning(f"Failed to create histogram: {e}")
        
        try:
            plot_time_roll(df, str(Path(cfg['plots']) / 'compound_trend.png'))
            logging.info("Time series plot created successfully")
        except Exception as e:
            logging.warning(f"Failed to create time series plot: {e}")
        
        logging.info(f"Plots saved to: {cfg['plots']}")
        print(f"Plots saved to: {cfg['plots']}")

        t_total = time.perf_counter() - t0
        t_viz = t_total - t_ingest - t_pre - t_an
        logging.info(f"Timing (s) | total={t_total:.3f} | ingest={t_ingest:.3f} | preprocess={t_pre:.3f} | analyse={t_an:.3f} | viz={t_viz:.3f} | Records: {total_records}")
        logging.info(f"Average processing time per record: {(t_total/total_records)*1000:.2f}ms")
        print("Pipeline completed successfully!")
        return 0
    except Exception as e:
        logging.exception(f"Pipeline failed: {e}")
        print("Pipeline failed. See log for details:", cfg['log'])
        return 1


def main():
    # Works with Run button (defaults) or CLI (overrides)
    args = parse_args()
    cfg = load_config_if_any(args)
    # Configure logging early to capture validation messages
    configure_logging(cfg.get('log', DEFAULT_LOG))
    validate_config(cfg)
    rc = run_pipeline_human(cfg)
    sys.exit(rc)


if __name__ == '__main__':
    main()

