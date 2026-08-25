# Placeholder for visualise.py
"""
Visualization Module for Sentiment Analysis Pipeline

Creates publication-quality visualizations for sentiment analysis results.
All visualizations are saved at 300 DPI for high-quality printing and
presentations. Color schemes are chosen for accessibility and clarity.

"""

# Import the libraries we need for creating charts
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
import seaborn as sns

# Set up the style for our charts to make them look professional
plt.style.use('default')         # Use the default matplotlib style
sns.set_palette("husl")          # Set nice colors for our charts

"# The following 22-62 lines were adapted from <https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.hist.html>"
def plot_compound_hist(df: pd.DataFrame, out_path: str) -> None:
    """
    Create a histogram showing the distribution of compound sentiment scores.

    A histogram shows how many times each score appears. This helps us see
    if most messages are positive, negative, or neutral.

    Args:
        df: DataFrame with sentiment scores (must have 'compound' column)
        out_path: Where to save the chart
    """
    # Validate input
    if df.empty or 'compound' not in df.columns:
        print("Warning: Cannot create histogram - missing 'compound' column or empty dataframe")
        return
    
    # Create the directory if it doesn't exist
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)

    # Create a new figure
    plt.figure(figsize=(10, 6))  # figsize=(width, height) in inches

    # Create the histogram
    # bins=20 means we divide the data into 20 groups
    # alpha=0.7 makes the bars slightly transparent
    # color='skyblue' makes the bars blue
    # edgecolor='black' adds black lines around each bar
    plt.hist(df['compound'], bins=20, alpha=0.7, color='skyblue', edgecolor='black')

    # Calculate and add statistical markers
    mean_score = df['compound'].mean()  # Calculate the average
    median_score = df['compound'].median()  # Calculate the median
    
    # Add vertical lines for mean and median
    plt.axvline(mean_score, color='red', linestyle='--', linewidth=2,
                label=f'Mean: {mean_score:.3f}')
    plt.axvline(median_score, color='green', linestyle='--', linewidth=2,
                label=f'Median: {median_score:.3f}')

    # Add labels and title to make the chart clear
    plt.title('Distribution of Sentiment Scores', fontsize=16, fontweight='bold')
    plt.xlabel('Compound Sentiment Score', fontsize=12)
    plt.ylabel('Number of Messages', fontsize=12)
    plt.legend()  # Show the legend (mean and median lines)
    plt.grid(True, alpha=0.3)  # Add a light grid to help read values
    plt.tight_layout()  # Make sure everything fits nicely

    # Save the chart as a PNG image file
    try:
        plt.savefig(p, dpi=300, bbox_inches='tight')  # dpi=300 makes it high quality
        plt.close()  # Close the figure to free up memory
    except Exception as e:
        print(f"Error saving histogram to {out_path}: {e}")
        plt.close()
        raise

"# The following 65-131 lines were adapted from <https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.plot.html>"
def plot_time_roll(df: pd.DataFrame, out_path: str, window: int = 5, time_field: str = 'timestamp') -> None:
    """
    Create a line plot showing sentiment trends over time.

    This chart shows how sentiment changes as time passes. We use a "rolling average"
    which smooths out the line by averaging nearby points together.

    Args:
        df: DataFrame with timestamps and sentiment scores (must have 'compound' and time_field columns)
        out_path: Where to save the chart
        window: How many points to average together (default: 5)
        time_field: Name of the column with timestamps (default: 'timestamp')
    """
    # Validate input
    if df.empty:
        print("Warning: Cannot create time series plot - empty dataframe")
        return
    
    if 'compound' not in df.columns:
        print("Warning: Cannot create time series plot - missing 'compound' column")
        return
    
    # Create the directory if it doesn't exist
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)

    # Check if we have a timestamp column
    if time_field not in df.columns:
        print(f"Warning: Cannot create time series plot - missing '{time_field}' column")
        return

    # Make a copy of our data so we don't change the original
    df_copy = df.copy()

    # Convert timestamp strings to actual date/time objects
    try:
        df_copy[time_field] = pd.to_datetime(df_copy[time_field], errors='coerce')
    except Exception as e:
        print(f"Warning: Error parsing timestamps: {e}")
        return

    # Remove any rows where the timestamp couldn't be converted
    original_count = len(df_copy)
    df_copy = df_copy.dropna(subset=[time_field])
    
    # Log if we dropped many rows
    if len(df_copy) < original_count * 0.5:  # If we lost more than 50% of data
        dropped = original_count - len(df_copy)
        print(f"Warning: Dropped {dropped} rows with invalid timestamps ({dropped/original_count*100:.1f}%)")

    # If we have no valid timestamps, exit
    if df_copy.empty:
        print("Warning: No valid timestamps found after processing")
        return

    # Sort our data by time (earliest first)
    df_copy = df_copy.sort_values(time_field)

    # Calculate rolling average
    # This smooths out the line by averaging nearby points
    rolling = df_copy['compound'].rolling(window=window, min_periods=1).mean()

    # Create a new figure for our chart
    plt.figure(figsize=(12, 6))

    # Plot the smoothed line (rolling average)
    plt.plot(df_copy[time_field], rolling, linewidth=2, color='blue', 
             label=f'Rolling Average (window={window})')

    # Plot individual points as dots (limit to avoid overcrowding)
    if len(df_copy) <= 500:
        # Show all points if dataset is small
        plt.scatter(df_copy[time_field], df_copy['compound'], alpha=0.6, color='red', 
                    s=30, label='Individual Scores')
    else:
        # Sample points for large datasets to improve performance
        sample_df = df_copy.sample(n=min(500, len(df_copy)), random_state=42)
        plt.scatter(sample_df[time_field], sample_df['compound'], alpha=0.6, color='red', 
                    s=30, label='Individual Scores (sampled)')

    # Add a horizontal line at zero (neutral sentiment)
    plt.axhline(y=0, color='black', linestyle='-', alpha=0.5, linewidth=1, label='Neutral Sentiment')

    # Add labels and title
    plt.title('Sentiment Trend Over Time', fontsize=16, fontweight='bold')
    plt.xlabel('Time', fontsize=12)
    plt.ylabel('Compound Sentiment Score', fontsize=12)
    plt.legend()  # Show what each line/point means
    plt.grid(True, alpha=0.3)  # Add a light grid
    plt.xticks(rotation=45)  # Rotate time labels so they don't overlap
    plt.tight_layout()  # Make sure everything fits

    # Save the chart
    try:
        plt.savefig(p, dpi=300, bbox_inches='tight')
        plt.close()  # Free up memory
    except Exception as e:
        print(f"Error saving time series plot to {out_path}: {e}")
        plt.close()
        raise