import pandas as pd
import sys


def load_dataframes():
    """Load all three CSV files into dataframes"""
    try:
        # Load the rankings file
        rankings_df = pd.read_csv("FantasyPros_2025_Draft_ALL_Rankings.csv")
        print("Rankings DataFrame loaded successfully!")
        print(f"Shape: {rankings_df.shape}")
        print("Columns:", list(rankings_df.columns))
        print()

        # Load the rookies rankings file
        rookies_df = pd.read_csv("FantasyPros_2025_Rookies_ALL_Rankings.csv")
        print("Rookies DataFrame loaded successfully!")
        print(f"Shape: {rookies_df.shape}")
        print("Columns:", list(rookies_df.columns))
        print()

        # Load the mock draft output file
        mock_draft_df = pd.read_csv("mock_draft_output.csv")
        print("Mock Draft DataFrame loaded successfully!")
        print(f"Shape: {mock_draft_df.shape}")
        print("Columns:", list(mock_draft_df.columns))
        print()

        return rankings_df, rookies_df, mock_draft_df

    except FileNotFoundError as e:
        print(f"Error: Could not find file - {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error loading files: {e}")
        sys.exit(1)


def search_player_by_lastname(lastname, rankings_df, rookies_df, mock_draft_df):
    """Search for players by last name in all three dataframes"""
    lastname = lastname.strip().lower()

    if not lastname:
        print("Please enter a valid last name.")
        return

    print(f"\n=== SEARCHING FOR LAST NAME: '{lastname.upper()}' ===")

    # Search in mock draft dataframe
    mock_matches = mock_draft_df[
        mock_draft_df['player'].str.lower().str.contains(lastname, na=False)
    ]

    # Search in rankings dataframe
    rankings_matches = rankings_df[
        rankings_df['PLAYER NAME'].str.lower().str.contains(lastname, na=False)
    ]

    # Search in rookies dataframe
    rookies_matches = rookies_df[
        rookies_df['PLAYER NAME'].str.lower().str.contains(lastname, na=False)
    ]

    # Display results
    print(f"\n--- MOCK DRAFT RESULTS ({len(mock_matches)} matches) ---")
    if len(mock_matches) > 0:
        print(mock_matches.to_string(index=False))
    else:
        print("No matches found in mock draft data.")

    print(f"\n--- RANKINGS RESULTS ({len(rankings_matches)} matches) ---")
    if len(rankings_matches) > 0:
        print(rankings_matches.to_string(index=False))
    else:
        print("No matches found in rankings data.")

    print(f"\n--- ROOKIES RESULTS ({len(rookies_matches)} matches) ---")
    if len(rookies_matches) > 0:
        print(rookies_matches.to_string(index=False))
    else:
        print("No matches found in rookies data.")

    print("-" * 80)


def display_dataframes_preview(rankings_df, rookies_df, mock_draft_df):
    """Display preview of all three dataframes"""
    print("=" * 80)
    print("MOCK DRAFT OUTPUT DATAFRAME PREVIEW:")
    print("=" * 80)
    print(mock_draft_df.head(10).to_string(index=False))
    print(f"\nTotal rows in mock draft: {len(mock_draft_df)}")

    print("\n" + "=" * 80)
    print("RANKINGS DATAFRAME PREVIEW:")
    print("=" * 80)
    print(rankings_df.head(10).to_string(index=False))
    print(f"\nTotal rows in rankings: {len(rankings_df)}")

    print("\n" + "=" * 80)
    print("ROOKIES DATAFRAME PREVIEW:")
    print("=" * 80)
    print(rookies_df.head(10).to_string(index=False))
    print(f"\nTotal rows in rookies: {len(rookies_df)}")
    print("=" * 80)


def main():
    """Main function to run the CLI tool"""
    print("Fantasy Football Player Lookup Tool")
    print("=" * 50)

    # Load dataframes
    rankings_df, rookies_df, mock_draft_df = load_dataframes()

    # Display dataframe previews
    display_dataframes_preview(rankings_df, rookies_df, mock_draft_df)

    print("\nCLI Player Search Tool")
    print("Enter player last names to search (or 'quit' to exit)")
    print("=" * 50)

    # CLI loop
    while True:
        try:
            user_input = input("\nEnter last name (or 'quit'): ").strip()

            if user_input.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break

            if user_input:
                search_player_by_lastname(user_input, rankings_df, rookies_df, mock_draft_df)
            else:
                print("Please enter a valid last name or 'quit' to exit.")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"An error occurred: {e}")


if __name__ == "__main__":
    main()