"""
Generate sample Premier League match data for testing the training pipeline
Creates realistic match data with proper format for the prediction system
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

def generate_sample_premier_league_data(num_matches=500, output_file='data/sample_premier_league_data.csv'):
    """
    Generate sample Premier League match data with realistic statistics
    
    Args:
        num_matches: Number of matches to generate
        output_file: Output CSV file path
        
    Returns:
        DataFrame with generated match data
    """
    print(f"Generating {num_matches} sample Premier League matches...")
    
    # Premier League teams (2020-21 season)
    teams = [
        'Arsenal', 'Aston Villa', 'Brighton', 'Burnley', 'Chelsea', 'Crystal Palace',
        'Everton', 'Fulham', 'Leeds United', 'Leicester City', 'Liverpool', 
        'Manchester City', 'Manchester Utd', 'Newcastle Utd', 'Sheffield Utd',
        'Southampton', 'Tottenham', 'West Brom', 'West Ham', 'Wolves'
    ]
    
    # Team strength ratings (affects goal scoring probability)
    team_strength = {
        'Manchester City': 0.9, 'Liverpool': 0.85, 'Chelsea': 0.8, 'Manchester Utd': 0.75,
        'Arsenal': 0.7, 'Tottenham': 0.7, 'Leicester City': 0.65, 'West Ham': 0.6,
        'Everton': 0.6, 'Leeds United': 0.55, 'Aston Villa': 0.55, 'Wolves': 0.55,
        'Crystal Palace': 0.5, 'Southampton': 0.5, 'Brighton': 0.45, 'Newcastle Utd': 0.45,
        'Burnley': 0.4, 'Fulham': 0.35, 'West Brom': 0.3, 'Sheffield Utd': 0.25
    }
    
    matches = []
    
    # Generate random matches
    for i in range(num_matches):
        # Select random teams (ensure they're different)
        home_team = random.choice(teams)
        away_team = random.choice([t for t in teams if t != home_team])
        
        # Calculate goal probabilities based on team strength and home advantage
        home_strength = team_strength[home_team] + 0.1  # Home advantage
        away_strength = team_strength[away_team]
        
        # Generate goals using Poisson distribution
        home_goals = np.random.poisson(home_strength * 2.5)  # Average ~2.5 goals per team
        away_goals = np.random.poisson(away_strength * 2.0)   # Away teams score less
        
        # Ensure reasonable goal counts (0-6 goals per team)
        home_goals = min(home_goals, 6)
        away_goals = min(away_goals, 6)
        
        # Generate random date within the season
        start_date = datetime(2020, 9, 12)  # Season start
        end_date = datetime(2021, 5, 23)    # Season end
        random_date = start_date + timedelta(
            days=random.randint(0, (end_date - start_date).days)
        )
        
        # Format date like in the real data
        date_str = random_date.strftime('%a %b %d %Y')
        
        # Create match record
        match = {
            'Round': random.randint(1, 38),  # Premier League has 38 rounds
            'Date': date_str,
            'Team 1': home_team,
            'FT': f'{home_goals}–{away_goals}',  # Full time score
            'Team 2': away_team
        }
        
        matches.append(match)
    
    # Create DataFrame
    df = pd.DataFrame(matches)
    
    # Sort by date
    df['Date_parsed'] = pd.to_datetime(df['Date'])
    df = df.sort_values('Date_parsed').drop('Date_parsed', axis=1)
    
    # Reset index
    df = df.reset_index(drop=True)
    
    # Create output directory if it doesn't exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Save to CSV
    df.to_csv(output_file, index=False)
    
    print(f"✓ Generated {len(df)} matches and saved to {output_file}")
    
    # Display sample statistics
    print("\nSample Data Statistics:")
    print(f"  Teams: {len(df['Team 1'].unique())} unique teams")
    print(f"  Date range: {df['Date'].min()} to {df['Date'].max()}")
    
    # Parse scores to show goal statistics
    def parse_score(score):
        parts = score.split('–')
        return int(parts[0]), int(parts[1])
    
    scores = df['FT'].apply(parse_score)
    home_goals = [s[0] for s in scores]
    away_goals = [s[1] for s in scores]
    
    print(f"  Average home goals: {np.mean(home_goals):.2f}")
    print(f"  Average away goals: {np.mean(away_goals):.2f}")
    
    # Result distribution
    results = []
    for home, away in scores:
        if home > away:
            results.append('Home Win')
        elif home < away:
            results.append('Away Win')
        else:
            results.append('Draw')
    
    result_counts = pd.Series(results).value_counts()
    print(f"  Result distribution:")
    for result, count in result_counts.items():
        print(f"    {result}: {count} ({count/len(results)*100:.1f}%)")
    
    return df

def create_enhanced_sample_data(num_matches=800, output_file='data/enhanced_sample_data.csv'):
    """
    Create enhanced sample data with additional features for better model training
    
    Args:
        num_matches: Number of matches to generate
        output_file: Output CSV file path
        
    Returns:
        DataFrame with enhanced match data
    """
    print(f"Creating enhanced sample dataset with {num_matches} matches...")
    
    # Generate base data
    df = generate_sample_premier_league_data(num_matches, output_file)
    
    # Add additional features that could be useful for prediction
    np.random.seed(42)  # For reproducibility
    
    # Add match statistics (simulated)
    df['Home_Shots'] = np.random.poisson(12, len(df))  # Average shots per match
    df['Away_Shots'] = np.random.poisson(10, len(df))  # Away teams typically have fewer shots
    
    df['Home_Shots_On_Target'] = df['Home_Shots'] * np.random.uniform(0.3, 0.6, len(df))
    df['Away_Shots_On_Target'] = df['Away_Shots'] * np.random.uniform(0.3, 0.6, len(df))
    
    df['Home_Possession'] = np.random.uniform(35, 65, len(df))  # Possession percentage
    df['Away_Possession'] = 100 - df['Home_Possession']
    
    df['Home_Fouls'] = np.random.poisson(8, len(df))
    df['Away_Fouls'] = np.random.poisson(8, len(df))
    
    df['Home_Corners'] = np.random.poisson(5, len(df))
    df['Away_Corners'] = np.random.poisson(4, len(df))
    
    df['Home_Yellow_Cards'] = np.random.poisson(2, len(df))
    df['Away_Yellow_Cards'] = np.random.poisson(2, len(df))
    
    df['Home_Red_Cards'] = np.random.binomial(1, 0.1, len(df))  # 10% chance of red card
    df['Away_Red_Cards'] = np.random.binomial(1, 0.1, len(df))
    
    # Round numerical columns
    for col in ['Home_Shots_On_Target', 'Away_Shots_On_Target', 'Home_Possession', 'Away_Possession']:
        df[col] = df[col].round(1)
    
    # Save enhanced data
    df.to_csv(output_file, index=False)
    
    print(f"✓ Enhanced dataset saved to {output_file}")
    print(f"  Total features: {len(df.columns)}")
    print(f"  Additional features: {len(df.columns) - 5}")  # Original had 5 columns
    
    return df

if __name__ == "__main__":
    # Generate both basic and enhanced sample datasets
    print("="*60)
    print("SAMPLE DATA GENERATION")
    print("="*60)
    
    # Create data directory
    os.makedirs('data', exist_ok=True)
    
    # Generate basic sample data
    basic_data = generate_sample_premier_league_data(
        num_matches=600, 
        output_file='data/sample_premier_league_data.csv'
    )
    
    print("\n" + "-"*60)
    
    # Generate enhanced sample data
    enhanced_data = create_enhanced_sample_data(
        num_matches=800,
        output_file='data/enhanced_sample_data.csv'
    )
    
    print("\n" + "="*60)
    print("✓ SAMPLE DATA GENERATION COMPLETE")
    print("="*60)
    print("Files created:")
    print("  - data/sample_premier_league_data.csv (basic)")
    print("  - data/enhanced_sample_data.csv (enhanced)")
    print("\nYou can now run the training pipeline with either dataset.")