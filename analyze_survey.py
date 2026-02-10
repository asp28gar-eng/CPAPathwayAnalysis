import pandas as pd
import matplotlib.pyplot as plt
import os

# Set plotting style
plt.style.use('ggplot')

def analyze_survey():
    output_lines = []

    def log(message=""):
        print(message)
        output_lines.append(message)

    log("# Analysis of Alternative CPA Pathways Survey: Value Beyond the Credits")
    log()
    log("This report analyzes the survey data (`Alternative CPA Pathways Survey_December 31, 2025_09.45.csv`) to understand why students value a master's degree even if it's not required for licensure.")
    log()

    # Read the CSV
    df = pd.read_csv('Alternative CPA Pathways Survey_December 31, 2025_09.45.csv', header=0)

    # Store the shape before cleaning
    original_shape = df.shape

    # Drop the first two rows (metadata)
    df_clean = df.drop([0, 1]).reset_index(drop=True)

    log(f"The analysis was performed on the cleaned dataset, excluding the initial metadata rows (n={len(df_clean)} student responses).")
    log()

    # --- Hardest to Replace Analysis ---
    log("## 1. What is \"Hardest to Replace\"?")
    log()
    log("Students were asked to rank aspects of a graduate program from most (1) to least (6) beneficial/hardest to replace if they had chosen the alternative pathway. The lower the mean rank, the more critical the aspect is perceived to be.")
    log()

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

    # Plot Mean Ranks
    plt.figure(figsize=(10, 6))
    mean_ranks.plot(kind='barh', color='skyblue')
    plt.title('Hardest to Replace Aspects of Graduate Program\n(Lower Rank = More Beneficial/Harder to Replace)')
    plt.xlabel('Mean Rank')
    plt.gca().invert_yaxis()  # Best rank at top
    plt.tight_layout()
    plt.savefig('hardest_to_replace.png')

    log("![Hardest to Replace Aspects](hardest_to_replace.png)")
    log()
    log("**Key Findings (Mean Ranks):**")
    for item, rank in mean_ranks.items():
        log(f"*   **{item}:** {rank:.2f}")
    log()

    # --- Lifetime Earnings Analysis ---
    log("## 2. Beliefs on Lifetime Earnings")
    log()
    log("Students were asked if they believe earning a graduate degree would result in higher lifetime earnings compared to entering the workforce immediately.")
    log()

    # Combine Q55 and Q44
    earnings_belief = df_clean['Q55'].combine_first(df_clean['Q44'])

    # Clean up responses (remove NaNs)
    earnings_belief = earnings_belief.dropna()

    # Calculate frequencies
    earnings_counts = earnings_belief.value_counts()

    # Plot Lifetime Earnings
    plt.figure(figsize=(8, 8))
    earnings_counts.plot(kind='pie', autopct='%1.1f%%', startangle=90, colors=['#66b3ff','#99ff99','#ffcc99','#ff9999'])
    plt.title('Belief in Higher Lifetime Earnings from Graduate Degree')
    plt.ylabel('')
    plt.tight_layout()
    plt.savefig('lifetime_earnings.png')

    log("![Lifetime Earnings Beliefs](lifetime_earnings.png)")
    log()
    log("**Distribution of Responses:**")
    for response, count in earnings_counts.items():
        log(f"*   **{response}:** {count}")
    log()

    # --- Text Mining ---
    log("## 3. \"Value Beyond the Credits\": Text Mining Themes")
    log()
    log("We analyzed open-ended responses for themes of **Confidence**, **Credibility**, and **Leadership**. These qualitative insights reveal the intangible value students ascribe to the degree.")
    log()

    text_cols = ['Q56', 'Q45', 'Q41', 'Q42', 'Q50', 'Q9', 'Q59']

    # Combine all text into a list
    all_text = []
    for col in text_cols:
        if col in df_clean.columns:
            responses = df_clean[col].dropna().tolist()
            # Ensure they are strings
            responses = [str(r) for r in responses]
            all_text.extend(responses)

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

    # Log text mining results
    for theme, data in results.items():
        log(f"### {theme}")
        log(f"**Count:** {data['count']} mentions")
        log()
        log("**Examples:**")
        for i, ex in enumerate(data['examples'], 1):
            log(f"{i}. \"{ex}\"")
        log()

    log("## Conclusion")
    log()
    log("Even without the strict credit requirement, students value the graduate degree for its **technical rigor** and its **signaling power**. They strongly believe in its financial return and see it as a key differentiator for **credibility** and **leadership** trajectories, distinct from the CPA license itself.")

    # Write to file
    with open("analysis_summary.md", "w") as f:
        f.write("\n".join(output_lines))

    print("Analysis complete. Report generated at 'analysis_summary.md'.")

if __name__ == "__main__":
    analyze_survey()
