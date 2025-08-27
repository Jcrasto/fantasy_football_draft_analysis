import pandas as pd
import numpy as np
import ast
import re
from typing import List, Dict


def read_mock_draft_csv(filepath: str) -> pd.DataFrame:
    """
    Read the mock draft CSV file and process the position column properly.

    Args:
        filepath (str): Path to the CSV file

    Returns:
        pd.DataFrame: Processed dataframe with expanded positions
    """
    # Read the CSV file
    df = pd.read_csv(filepath)

    # Clean and process the position column
    def parse_positions(pos_str):
        """Parse position string into a list of positions"""
        if pd.isna(pos_str) or pos_str == '[]' or pos_str == '':
            return []

        try:
            # Handle string representation of lists
            if pos_str.startswith('[') and pos_str.endswith(']'):
                # Use ast.literal_eval for safe evaluation
                return ast.literal_eval(pos_str)
            else:
                # Handle cases where it might be a simple string
                return [pos_str.strip()]
        except (ValueError, SyntaxError):
            # If parsing fails, try to extract positions manually
            # Remove brackets and quotes, split by comma
            cleaned = re.sub(r'[\[\]"\']', '', pos_str)
            if cleaned:
                return [pos.strip() for pos in cleaned.split(',') if pos.strip()]
            return []

    # Parse positions
    df['positions_list'] = df['pos'].apply(parse_positions)

    return df


def expand_positions_for_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Expand the dataframe so each position gets its own row for analysis.

    Args:
        df (pd.DataFrame): Original dataframe with position lists

    Returns:
        pd.DataFrame: Expanded dataframe with one row per player-position combination
    """
    expanded_rows = []

    for idx, row in df.iterrows():
        positions = row['positions_list']

        if not positions:  # Handle empty position lists
            # Create a row with 'Unknown' position
            expanded_row = row.copy()
            expanded_row['position'] = 'Unknown'
            expanded_rows.append(expanded_row)
        else:
            # Create a row for each position
            for pos in positions:
                expanded_row = row.copy()
                expanded_row['position'] = pos
                expanded_rows.append(expanded_row)

    return pd.DataFrame(expanded_rows)


def calculate_position_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate 5-number summary (min, Q1, median, Q3, max) for average_cost by position.

    Args:
        df (pd.DataFrame): Expanded dataframe with individual positions

    Returns:
        pd.DataFrame: Summary statistics by position
    """
    # Group by position and calculate summary statistics
    summary_stats = []

    for position in sorted(df['position'].unique()):
        pos_data = df[df['position'] == position]['average_cost'].dropna()

        if len(pos_data) > 0:
            stats = {
                'position': position,
                'count': len(pos_data),
                'min': pos_data.min(),
                'q1': pos_data.quantile(0.25),
                'median': pos_data.median(),
                'q3': pos_data.quantile(0.75),
                'max': pos_data.max(),
                'mean': pos_data.mean(),
                'std': pos_data.std()
            }
            summary_stats.append(stats)

    return pd.DataFrame(summary_stats)


def analyze_mock_draft_positions(filepath: str) -> tuple:
    """
    Complete analysis pipeline: read CSV, expand positions, calculate summaries.

    Args:
        filepath (str): Path to the CSV file

    Returns:
        tuple: (original_df, expanded_df, position_summary)
    """
    # Read and process the CSV
    df = read_mock_draft_csv(filepath)

    # Expand positions for analysis
    expanded_df = expand_positions_for_analysis(df)

    # Calculate position summaries
    position_summary = calculate_position_summary(expanded_df)

    return df, expanded_df, position_summary


# Example usage:
if __name__ == "__main__":
    # Example of how to use the functions
    filepath = "mock_draft_output.csv"

    try:
        original_df, expanded_df, summary = analyze_mock_draft_positions(filepath)

        print("Original DataFrame shape:", original_df.shape)
        print("\nExpanded DataFrame shape:", expanded_df.shape)
        print("\nPosition Summary:")
        print(summary.round(3))

        print("\nDistinct positions found:")
        print(sorted(expanded_df['position'].unique()))

    except FileNotFoundError:
        print(f"File {filepath} not found. Please check the file path.")
    except Exception as e:
        print(f"Error processing file: {e}")