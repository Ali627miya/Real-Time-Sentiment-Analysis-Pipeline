# Real-Time Sentiment Analysis Pipeline

## Overview

Welcome to the **Real-Time Sentiment Analysis Pipeline**! This lightweight, Python-based tool is designed to monitor public sentiment from customer feedback and social media data. It simulates real-time data ingestion, cleans and preprocesses text, analyzes sentiment using VADER, and generates visualizations and summarized results.

**Key Highlights:**
- **Modular Design**: Easy to understand and extend.
- **Configurable CLI**: Run with defaults or customize via command-line.
- **Stakeholder-Friendly**: Outputs suitable for non-technical users.
- **Production-Ready**: Handles large datasets efficiently.

The project has two phases:
- **Phase 1**: Exploratory notebook (`prototype.ipynb`) for proof-of-concept.
- **Phase 2**: Modular scripts for scalable execution.

## Features

- **Real-Time Simulation**: Processes data in chunks to mimic live streaming.
- **Smart Preprocessing**: Cleans text while keeping VADER essentials (punctuation, emojis).
- **Sentiment Analysis**: VADER for social media; fallback for reliability.
- **Visualizations**: Histogram and time-series plots for insights.
- **CLI Interface**: Full control with logging and error handling.
- **Outputs**: CSV results + high-quality PNG plots.

## Folder Structure

```
sentiment_pipeline_assignment-3/
├── scripts/                    # Modular pipeline scripts
│   ├── prototype.ipynb         # Exploratory notebook (Phase 1)
│   ├── main.py                 # Pipeline orchestrator
│   ├── ingest.py               # Data ingestion in chunks
│   ├── preprocess.py           # Text cleaning & prep
│   ├── analyse.py              # Sentiment scoring (VADER)
│   └── visualise.py            # Plot generation
├── data/                       # Input data
│   ├── sample_stream.jsonl     # Small sample dataset
│   └── sample_stream_large.jsonl # Large sample dataset
├── output/                     # Generated outputs
│   ├── results.csv             # Sentiment results
│   ├── results_large.csv       # Large dataset results
│   ├── pipeline.log            # Execution logs
│   └── plots/                  # Visualization plots
│       ├── compound_hist.png   # Sentiment histogram
│       └── compound_trend.png  # Time-series trend
├── README.md                   # This guide
└── requirements.txt            # Python dependencies
```

## Setup

### 1. Optional: Create a Virtual Environment
```bash
python -m venv .venv && source .venv/bin/activate  # macOS/Linux
# Or: .venv\Scripts\activate  # Windows
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```
- **Requirements**: Python 3.7+, pandas, nltk, vaderSentiment, matplotlib, seaborn.
- **Tip**: No internet needed for core functionality!

## Usage

### Running the Pipeline

Run with **defaults** (IDE-friendly) or **customize** via CLI.

#### Option A: Quick Start (Defaults)
Perfect for IDE "Run" buttons:
```bash
python scripts/main.py
```
- Processes `data/sample_stream_large.jsonl`.
- Outputs to `output/results_large.csv` and `output/plots/`.
- Chunk size: 10, Sleep: 0.0s.

#### Option B: Command-Line Examples

- **Small Dataset**:
  ```bash
  python scripts/main.py \
    --input data/sample_stream.jsonl \
    --output output/results.csv \
    --plots output/plots
  ```

- **Large Dataset (Custom Settings)**:
  ```bash
  python scripts/main.py \
    --input data/sample_stream_large.jsonl \
    --output output/results_large.csv \
    --chunk-size 50 \
    --sleep 0.0 \
    --plots output/plots \
    --log output/pipeline_large.log
  ```

- **With Config File** (Optional):
  Create `config.json` and run:
  ```bash
  python scripts/main.py --config config.json
  ```

#### CLI Options
- `--input`: Input JSONL file (default: `data/sample_stream_large.jsonl`)
- `--output`: Output CSV file (default: `output/results_large.csv`)
- `--plots`: Plots directory (default: `output/plots`)
- `--log`: Log file path (default: `output/pipeline.log`)
- `--chunk-size`: Records per chunk (default: 10)
- `--sleep`: Delay between chunks (default: 0.0)
- `--config`: JSON config file path

### Outputs
- **CSV**: Processed data with sentiment scores (neg, neu, pos, compound) and categories.
- **Plots**: 300 DPI PNGs for histogram and trends.
- **Logs**: Detailed run info in the log file.

## Notes & Troubleshooting

- **Sentiment**: VADER for social media; simple fallback if unavailable.
- **NLTK**: No auto-downloads in scripts. For notebook, run:
  ```python
  import nltk
  nltk.download('punkt')
  nltk.download('stopwords')
  nltk.download('wordnet')
  nltk.download('omw-1.4')
  ```
- **Plots**: Directories auto-created; check permissions if issues.
- **Performance**: Boost speed with larger `--chunk-size` and `--sleep 0`.
- **Errors**: Review logs. Common: missing files, encoding issues.

## What's Included

- **Modular Scripts**: Reusable for ingestion, preprocessing, analysis, visualization.
- **Notebook**: `prototype.ipynb` with exploration and insights.
- **Sample Data**: JSONL files with simulated messages.
- **Outputs**: CSV and plots for easy reporting.

## Submission Checklist

- [ ] `scripts/` (all modules: `main.py`, `ingest.py`, etc., + `prototype.ipynb`)
- [ ] `prototype.ipynb` (Phase 1)
- [ ] `data/sample_stream.jsonl` (unchanged)
- [ ] `output/` (CSV + plots)
- [ ] `README.md` (this file)
- [ ] `requirements.txt`

## Reference

Nltk documentation (https://www.nltk.org/)
https://www.nltk.org/api/nltk.sentiment.html
matplotlib documentation: https://matplotlib.org/
seaborn documentation: https://seaborn.pydata.org/
pandas documentation: https://pandas.pydata.org/
https://spotintelligence.com/2023/09/18/top-20-essential-text-cleaning-techniques-practical-how-to-guide-in-python/
https://hex.tech/templates/data-visualization/python-visualization/
https://medium.com/@anoopjohny2000/exploring-sentiment-analysis-in-text-data-using-python-and-natural-language-processing-96fbce289661
https://huggingface.co/blog/sentiment-analysis-python
https://github.com/yrtnsari/Sentiment-Analysis-NLP-with-Python/blob/main/shopee2021.ipynb
https://github.com/nltk/nltk_data/tree/gh-pages/packages/sentiment
https://www.clicdata.com/blog/sentiment-analysis-in-python/
https://www.youtube.com/watch?v=urrfJgHwIJA