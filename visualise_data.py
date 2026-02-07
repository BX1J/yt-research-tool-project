import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter

# ================= CONFIGURATION =================
CSV_FILE = 'top_videos_data.csv'
# =================================================

def load_and_clean_data(filename):
    try:
        df = pd.read_csv(filename)
        
        # 1. Convert 'Views' to millions for easier reading
        df['Views (Millions)'] = df['Views'] / 1_000_000
        
        # 2. Convert 'Publish Date' to datetime objects
        df['Publish Date'] = pd.to_datetime(df['Publish Date'])
        
        return df
    except FileNotFoundError:
        print(f"Error: '{filename}' not found. Make sure the CSV is in the same folder.")
        return None

def plot_channel_performance(df):
    """Generates a dashboard of 4 charts."""
    
    # Set the visual style
    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 2, figsize=(18, 12))
    plt.subplots_adjust(hspace=0.4, wspace=0.3)

    # --- Chart 1: Total Views by Channel (Bar Chart) ---
    # Who has the biggest reach in this dataset?
    total_views = df.groupby('Channel')['Views (Millions)'].sum().sort_values(ascending=False).reset_index()
    sns.barplot(
        data=total_views, 
        x='Views (Millions)', 
        y='Channel', 
        ax=axes[0, 0], 
        hue='Channel', 
        palette='viridis', 
        legend=False
    )
    axes[0, 0].set_title('Total Views by Channel (Top 5 Videos Combined)', fontsize=14, fontweight='bold')
    axes[0, 0].set_xlabel('Total Views (Millions)')

    # --- Chart 2: Consistency vs. Viral Hits (Box Plot) ---
    # A wide box means inconsistent views. A small box means they get consistent numbers.
    # The dots outside the box are "outliers" (super viral hits).
    sns.boxplot(
        data=df, 
        x='Views (Millions)', 
        y='Channel', 
        ax=axes[0, 1], 
        hue='Channel', 
        palette='rocket',
        legend=False
    )
    axes[0, 1].set_title('View Distribution (Consistency Check)', fontsize=14, fontweight='bold')
    axes[0, 1].set_xlabel('Views per Video (Millions)')

    # --- Chart 3: Performance Over Time (Scatter Plot) ---
    # Are older videos doing better? Is there a trend?
    sns.scatterplot(
        data=df, 
        x='Publish Date', 
        y='Views (Millions)', 
        hue='Channel', 
        s=100, 
        alpha=0.8, 
        ax=axes[1, 0],
        palette='deep'
    )
    axes[1, 0].set_title('Timeline: When were the hits published?', fontsize=14, fontweight='bold')
    axes[1, 0].tick_params(axis='x', rotation=45)

    # --- Chart 4: Top 10 Keywords (Horizontal Bar) ---
    # What topics appear most often in the tags?
    all_keywords = []
    # Drop rows with missing keywords first
    tags_series = df['Keywords'].dropna()
    for tags in tags_series:
        # Split by comma and strip whitespace
        cleaned_tags = [tag.strip() for tag in tags.split(',')]
        all_keywords.extend(cleaned_tags)
    
    # Count frequency
    keyword_counts = Counter(all_keywords).most_common(10)
    keywords_df = pd.DataFrame(keyword_counts, columns=['Keyword', 'Count'])
    
    sns.barplot(
        data=keywords_df, 
        x='Count', 
        y='Keyword', 
        ax=axes[1, 1], 
        hue='Keyword', 
        palette='magma',
        legend=False
    )
    axes[1, 1].set_title('Top 10 Most Used Keywords/Tags', fontsize=14, fontweight='bold')

    print("\n--- Generating Dashboard ---")
    plt.show()

def print_text_stats(df):
    """Prints useful insights to the console."""
    print("\n" + "="*40)
    print("      DATASET INSIGHTS      ")
    print("="*40)
    
    # 1. Top Performing Video
    top_video = df.loc[df['Views'].idxmax()]
    print(f"\n🏆 MOST VIEWED VIDEO:")
    print(f"   '{top_video['Title']}' by {top_video['Channel']}")
    print(f"   Views: {top_video['Views']:,}")

    # 2. Average Views per Channel
    print(f"\n📊 AVERAGE VIEWS PER CHANNEL (from this list):")
    avg_views = df.groupby('Channel')['Views'].mean().sort_values(ascending=False)
    for channel, views in avg_views.items():
        print(f"   {channel:20s}: {int(views):,} avg views")

    # 3. Oldest vs Newest
    print(f"\n📅 TIMELINE:")
    print(f"   Oldest Video: {df['Publish Date'].min().date()}")
    print(f"   Newest Video: {df['Publish Date'].max().date()}")

def main():
    df = load_and_clean_data(CSV_FILE)
    if df is not None:
        print_text_stats(df)
        plot_channel_performance(df)

if __name__ == '__main__':
    main()