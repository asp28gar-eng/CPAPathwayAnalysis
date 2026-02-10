import pandas as pd
import matplotlib.pyplot as plt
import re

# Set plotting style
plt.style.use('ggplot')

def analyze_survey():
    print("Loading data...")
    # Read the CSV
    df = pd.read_csv('Alternative CPA Pathways Survey_December 31, 2025_09.45.csv', header=0)

    # Store the shape before cleaning
    original_shape = df.shape
    print(f"Original shape: {original_shape}")

    # Drop the first two rows (metadata)
    # Row 0 (index 0) is the first row after header, Row 1 (index 1) is the second.
    df_clean = df.drop([0, 1]).reset_index(drop=True)

    print(f"Cleaned shape: {df_clean.shape}")
    print("Verifying metadata removal: First 5 rows of cleaned data:")
    print(df_clean.head())

    # --- Hardest to Replace Analysis ---
    print("\n--- Analyzing 'Hardest to Replace' ---")
    q24_cols = {
        'Q24_1': 'CPA Exam Preparation',
        'Q24_2': 'Networking Opportunities',
        'Q24_3': 'Interaction with Faculty',
        'Q24_4': 'Technical Accounting Skills',
        'Q24_5': 'Soft Skills (Leadership/Comm)',
        'Q24_6': 'Internship/Recruitment'
    }

    # Convert to numeric, coercing errors to NaN
    for col in q24_cols.keys():
        df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')

    # Calculate mean rank (Lower is better/harder to replace)
    mean_ranks = df_clean[list(q24_cols.keys())].mean().sort_values()

    # Rename index for better labels
    mean_ranks.index = [q24_cols[col] for col in mean_ranks.index]

    print("Mean Ranks (Lower = Harder to Replace):")
    print(mean_ranks)

    # Plot Mean Ranks
    plt.figure(figsize=(10, 6))
    mean_ranks.plot(kind='barh', color='skyblue')
    plt.title('Hardest to Replace Aspects of Graduate Program\n(Lower Rank = More Beneficial/Harder to Replace)')
    plt.xlabel('Mean Rank')
    plt.gca().invert_yaxis()  # Best rank at top
    plt.tight_layout()
    plt.savefig('hardest_to_replace.png')
    print("Saved 'hardest_to_replace.png'")

    # --- Lifetime Earnings Analysis ---
    print("\n--- Analyzing 'Lifetime Earnings' ---")
    # Combine Q55 and Q44
    # Assuming they are mutually exclusive or we just want all responses
    earnings_belief = df_clean['Q55'].combine_first(df_clean['Q44'])

    # Clean up responses (remove NaNs)
    earnings_belief = earnings_belief.dropna()

    # Calculate frequencies
    earnings_counts = earnings_belief.value_counts()
    print("Lifetime Earnings Beliefs:")
    print(earnings_counts)

    # Plot Lifetime Earnings
    plt.figure(figsize=(8, 8))
    earnings_counts.plot(kind='pie', autopct='%1.1f%%', startangle=90, colors=['#66b3ff','#99ff99','#ffcc99','#ff9999'])
    plt.title('Belief in Higher Lifetime Earnings from Graduate Degree')
    plt.ylabel('')
    plt.tight_layout()
    plt.savefig('lifetime_earnings.png')
    print("Saved 'lifetime_earnings.png'")

    # --- Text Mining ---
    print("\n--- Text Mining for Themes: Confidence, Credibility, Leadership ---")
    text_cols = ['Q56', 'Q45', 'Q41', 'Q42', 'Q50', 'Q9', 'Q59']

    # Combine all text into a list
    all_text = []
    for col in text_cols:
        if col in df_clean.columns:
            responses = df_clean[col].dropna().tolist()
            # Ensure they are strings
            responses = [str(r) for r in responses]
            all_text.extend(responses)

    print(f"Total text responses analyzed: {len(all_text)}")

    themes = {
        'Confidence': ['confidence', 'confident', 'sure of myself', 'self-assurance'],
        'Credibility': ['credibility', 'credible', 'trust', 'reputation', 'authority'],
        'Leadership': ['leadership', 'leader', 'lead', 'management', 'manage']
    }

    results = {theme: {'count': 0, 'examples': []} for theme in themes}

    for response in all_text:
        response_lower = response.lower()
        for theme, keywords in themes.items():
            if any(keyword in response_lower for keyword in keywords):
                results[theme]['count'] += 1
                # Add example if less than 5 stored
                if len(results[theme]['examples']) < 5:
                    # Clean up newlines for display
                    clean_response = response.replace('\n', ' ').strip()
                    results[theme]['examples'].append(clean_response)

    # Print results
    for theme, data in results.items():
        print(f"\nTheme: {theme}")
        print(f"Count: {data['count']}")
        print("Examples:")
        for i, ex in enumerate(data['examples'], 1):
            print(f"  {i}. \"{ex}\"")

if __name__ == "__main__":
    analyze_survey()
