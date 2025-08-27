import os
import logging
import pandas as pd
from pathlib import Path
import re


def get_files(path):
    only_files = [os.path.join(path, f) for f in os.listdir(path) if os.path.isfile(os.path.join(path, f))]
    logging.info(f"Found {len(only_files)} files in {path}")
    return only_files


def process_and_merge_draft_files(file_list):
    """
    Process and merge draft CSV files including both mock drafts and actual draft.

    Args:
        file_list: List of file paths to CSV files

    Returns:
        pandas.DataFrame: Merged dataframe with all mock drafts, actual draft, and position lists
    """

    dataframes = []

    for file_path in file_list:
        # Read the CSV file
        df = pd.read_csv(file_path)
        df = df.drop(columns=['bye'], errors='ignore')

        # Extract parentheses content from player names and append to position
        if 'player' in df.columns and 'pos' in df.columns:
            def process_player_name(row):
                player_name = str(row['player'])
                pos = str(row['pos']) if pd.notna(row['pos']) else ''

                # Look for content in parentheses
                match = re.search(r'\(([^)]+)\)', player_name)
                if match:
                    parentheses_with_content = match.group(0)  # Extract content with parentheses
                    # Remove parentheses and content from player name
                    clean_player_name = re.sub(r'\s*\([^)]+\)', '', player_name).strip()
                    # Append to position with a space (keeping the parentheses)
                    new_pos = f"{pos} {parentheses_with_content}".strip()
                    return clean_player_name, new_pos
                else:
                    return player_name, pos

            # Apply the function to update both player and pos columns
            df[['player', 'pos']] = df.apply(lambda row: pd.Series(process_player_name(row)), axis=1)

        # Extract MockDraftX or ActualDraft from filename using regex
        filename = Path(file_path).name
        mock_match = re.search(r'MockDraft(\d+)', filename)
        actual_match = re.search(r'ActualDraft', filename)

        if mock_match:
            mock_draft_num = mock_match.group(1)
            new_column_name = f'mockdraft{mock_draft_num}'
        elif actual_match:
            new_column_name = 'actualdraft'
        else:
            # Fallback if pattern doesn't match
            print(f"Warning: Could not extract Draft type from {filename}")
            new_column_name = f'draft_unknown'

        # Rename 'cost' column to the appropriate draft column name
        df = df.rename(columns={'cost': new_column_name})

        # Remove rows where player is "Empty"
        df = df[df['player'] != 'Empty']

        # Remove $ signs from the cost column
        df[new_column_name] = df[new_column_name].astype(str).str.replace('$', '')

        dataframes.append(df)

    # Check if we have any dataframes
    if not dataframes:
        return pd.DataFrame()

    # Start with the first dataframe
    merged_df = dataframes[0].copy()

    # Merge all subsequent dataframes
    for df in dataframes[1:]:
        merged_df = pd.merge(merged_df, df, on=['player'], how='outer', suffixes=('', '_dup'))

        # Handle duplicate pos columns by combining them
        pos_cols = [col for col in merged_df.columns if col.startswith('pos')]
        if len(pos_cols) > 1:

            # Combine position values into a list, removing duplicates and NaN values
            def combine_positions(row):
                positions = []
                for col in pos_cols:
                    try:
                        value = row[col]
                        if pd.isna(value):
                            continue

                        # Handle different data types
                        if isinstance(value, list):
                            # Value is already a list
                            pos_list = [str(pos).strip() for pos in value if pd.notna(pos)]
                        elif isinstance(value, str):
                            # Handle comma-separated string
                            if ',' in value:
                                pos_list = [pos.strip() for pos in value.split(',') if pos.strip()]
                            else:
                                pos_list = [value.strip()] if value.strip() else []
                        else:
                            # Convert other types to string
                            value_str = str(value).strip()
                            pos_list = [value_str] if value_str and value_str != 'nan' else []

                        # Add unique positions
                        for pos in pos_list:
                            if pos and pos not in positions:
                                positions.append(pos)

                    except Exception as e:
                        logging.info(f"Error processing position in column {col}, value: {row[col]}, type: {type(row[col])}")
                        logging.error(f"Error: {e}")
                        continue

                return positions

            merged_df['pos'] = merged_df.apply(combine_positions, axis=1)

            # Drop the duplicate pos columns
            merged_df = merged_df.drop(columns=[col for col in pos_cols if col != 'pos'])

    # If we only had one dataframe, convert pos to list format for consistency
    if len(dataframes) == 1 and 'pos' in merged_df.columns:
        def normalize_position(value):
            if pd.isna(value):
                return []
            elif isinstance(value, str):
                return [pos.strip() for pos in value.split(',') if pos.strip()]
            elif isinstance(value, (list, tuple)):
                return [str(pos).strip() for pos in value if pd.notna(pos)]
            else:
                return [str(value).strip()]

        merged_df['pos'] = merged_df['pos'].apply(normalize_position)

    # Handle case where pos column doesn't exist
    elif 'pos' not in merged_df.columns:
        merged_df['pos'] = [[] for _ in range(len(merged_df))]

    return merged_df


def calculate_average_cost(merged_df):
    """
    Calculate average cost across mockdraft columns only, ignoring NaN values and excluding actualdraft.

    Args:
        merged_df: pandas.DataFrame with mockdraft and potentially actualdraft columns

    Returns:
        pandas.DataFrame: Original dataframe with added 'average_cost' column
    """
    # Find all columns that start with 'mockdraft' (exclude 'actualdraft')
    mockdraft_cols = [col for col in merged_df.columns if col.startswith('mockdraft')]

    if not mockdraft_cols:
        logging.warning("Warning: No mockdraft columns found")
        return merged_df

    # Convert mockdraft columns to numeric (in case they're strings after $ removal)
    for col in mockdraft_cols:
        merged_df[col] = pd.to_numeric(merged_df[col], errors='coerce')

    # Also convert actualdraft column to numeric if it exists (but don't include in average)
    if 'actualdraft' in merged_df.columns:
        merged_df['actualdraft'] = pd.to_numeric(merged_df['actualdraft'], errors='coerce')

    # Calculate average across mockdraft columns only, ignoring NaN values
    merged_df['average_cost'] = merged_df[mockdraft_cols].mean(axis=1, skipna=True)
    merged_df = merged_df.sort_values("average_cost", ascending=False)

    return merged_df


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s - %(name)s [%(funcName)s:%(lineno)s] - %(levelname)s - %(message)s')
    files_list = get_files("2025_draft_files")
    merged_df = process_and_merge_draft_files(files_list)
    logging.info(f"Merged {len(merged_df)} draft files")
    merged_df = calculate_average_cost(merged_df)
    merged_df.to_csv("mock_draft_output.csv", index=False)