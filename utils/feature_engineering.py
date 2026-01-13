"""
Feature Engineering Utilities for Premier League Match Prediction

This module provides functions to create derived features from raw match statistics
including team form, home advantage metrics, head-to-head records, and rolling averages.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from datetime import datetime, timedelta


def calculate_team_form(df: pd.DataFrame, window: int = 5) -> pd.DataFrame:
    """
    Calculate team form based on recent match performance.
    
    Args:
        df: DataFrame with match data containing columns: Date, Team 1, Team 2, FT
        window: Number of recent matches to consider for form calculation
        
    Returns:
        DataFrame with additional columns for home and away team form
    """
    df = df.copy()
    
    # Parse the score from FT column (format: "X–Y" or "X-Y")
    df['home_goals'] = df['FT'].str.split('[–-]').str[0].astype(int)
    df['away_goals'] = df['FT'].str.split('[–-]').str[1].astype(int)
    
    # Create result columns
    df['home_result'] = np.where(df['home_goals'] > df['away_goals'], 3,  # Win = 3 points
                                np.where(df['home_goals'] == df['away_goals'], 1, 0))  # Draw = 1, Loss = 0
    df['away_result'] = np.where(df['away_goals'] > df['home_goals'], 3,
                                np.where(df['away_goals'] == df['home_goals'], 1, 0))
    
    # Convert date to datetime for sorting
    df['Date'] = pd.to_datetime(df['Date'], format='%a %b %d %Y', errors='coerce')
    df = df.sort_values('Date')
    
    # Calculate form for each team
    teams = pd.concat([df['Team 1'], df['Team 2']]).unique()
    team_form = {}
    
    for team in teams:
        # Get all matches for this team
        home_matches = df[df['Team 1'] == team][['Date', 'home_result']].rename(columns={'home_result': 'points'})
        away_matches = df[df['Team 2'] == team][['Date', 'away_result']].rename(columns={'away_result': 'points'})
        
        all_matches = pd.concat([home_matches, away_matches]).sort_values('Date')
        
        # Calculate rolling form (average points over last N matches)
        all_matches['form'] = all_matches['points'].rolling(window=window, min_periods=1).mean()
        
        # Store the latest form for each date
        team_form[team] = all_matches.set_index('Date')['form']
    
    # Add form to original dataframe
    df['home_form'] = df.apply(lambda row: team_form.get(row['Team 1'], {}).get(row['Date'], 1.0), axis=1)
    df['away_form'] = df.apply(lambda row: team_form.get(row['Team 2'], {}).get(row['Date'], 1.0), axis=1)
    
    return df


def compute_home_advantage_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute home advantage metrics for teams.
    
    Args:
        df: DataFrame with match data
        
    Returns:
        DataFrame with additional home advantage columns
    """
    df = df.copy()
    
    if 'home_goals' not in df.columns:
        df['home_goals'] = df['FT'].str.split('[–-]').str[0].astype(int)
        df['away_goals'] = df['FT'].str.split('[–-]').str[1].astype(int)
    
    # Calculate home advantage metrics for each team
    teams = pd.concat([df['Team 1'], df['Team 2']]).unique()
    home_advantage_metrics = {}
    
    for team in teams:
        # Home matches for this team
        home_matches = df[df['Team 1'] == team]
        away_matches = df[df['Team 2'] == team]
        
        if len(home_matches) > 0:
            home_goals_avg = home_matches['home_goals'].mean()
            home_wins = (home_matches['home_goals'] > home_matches['away_goals']).mean()
        else:
            home_goals_avg = 0
            home_wins = 0
            
        if len(away_matches) > 0:
            away_goals_avg = away_matches['away_goals'].mean()
            away_wins = (away_matches['away_goals'] > away_matches['home_goals']).mean()
        else:
            away_goals_avg = 0
            away_wins = 0
        
        # Home advantage = difference between home and away performance
        home_advantage_metrics[team] = {
            'home_advantage_goals': home_goals_avg - away_goals_avg,
            'home_advantage_wins': home_wins - away_wins
        }
    
    # Add metrics to dataframe
    df['home_advantage_goals'] = df['Team 1'].map(lambda x: home_advantage_metrics.get(x, {}).get('home_advantage_goals', 0))
    df['home_advantage_wins'] = df['Team 1'].map(lambda x: home_advantage_metrics.get(x, {}).get('home_advantage_wins', 0))
    
    return df


def create_head_to_head_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create head-to-head historical features between teams.
    
    Args:
        df: DataFrame with match data
        
    Returns:
        DataFrame with additional head-to-head columns
    """
    df = df.copy()
    
    if 'home_goals' not in df.columns:
        df['home_goals'] = df['FT'].str.split('[–-]').str[0].astype(int)
        df['away_goals'] = df['FT'].str.split('[–-]').str[1].astype(int)
    
    # Convert date for proper sorting
    if df['Date'].dtype == 'object':
        df['Date'] = pd.to_datetime(df['Date'], format='%a %b %d %Y', errors='coerce')
    
    df = df.sort_values('Date')
    
    # Calculate head-to-head records
    h2h_records = []
    
    for idx, row in df.iterrows():
        home_team = row['Team 1']
        away_team = row['Team 2']
        current_date = row['Date']
        
        # Get historical matches between these teams (before current date)
        historical = df[
            (df['Date'] < current_date) &
            (((df['Team 1'] == home_team) & (df['Team 2'] == away_team)) |
             ((df['Team 1'] == away_team) & (df['Team 2'] == home_team)))
        ]
        
        if len(historical) == 0:
            h2h_records.append({'h2h_home_wins': 0, 'h2h_away_wins': 0, 'h2h_draws': 0})
            continue
        
        # Count wins for current home team
        home_wins = 0
        away_wins = 0
        draws = 0
        
        for _, hist_match in historical.iterrows():
            if hist_match['Team 1'] == home_team:  # Home team was playing at home
                if hist_match['home_goals'] > hist_match['away_goals']:
                    home_wins += 1
                elif hist_match['home_goals'] < hist_match['away_goals']:
                    away_wins += 1
                else:
                    draws += 1
            else:  # Home team was playing away
                if hist_match['away_goals'] > hist_match['home_goals']:
                    home_wins += 1
                elif hist_match['away_goals'] < hist_match['home_goals']:
                    away_wins += 1
                else:
                    draws += 1
        
        h2h_records.append({
            'h2h_home_wins': home_wins,
            'h2h_away_wins': away_wins,
            'h2h_draws': draws
        })
    
    # Add to dataframe
    h2h_df = pd.DataFrame(h2h_records)
    df = pd.concat([df, h2h_df], axis=1)
    
    return df


def calculate_goal_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate goal scoring and conceding statistics for teams.
    
    Args:
        df: DataFrame with match data
        
    Returns:
        DataFrame with additional goal statistics columns
    """
    df = df.copy()
    
    if 'home_goals' not in df.columns:
        df['home_goals'] = df['FT'].str.split('[–-]').str[0].astype(int)
        df['away_goals'] = df['FT'].str.split('[–-]').str[1].astype(int)
    
    # Convert date for proper sorting
    if df['Date'].dtype == 'object':
        df['Date'] = pd.to_datetime(df['Date'], format='%a %b %d %Y', errors='coerce')
    
    df = df.sort_values('Date')
    
    # Calculate goal statistics for each team up to each match
    teams = pd.concat([df['Team 1'], df['Team 2']]).unique()
    
    # Initialize columns
    df['home_goals_scored_avg'] = 0.0
    df['home_goals_conceded_avg'] = 0.0
    df['away_goals_scored_avg'] = 0.0
    df['away_goals_conceded_avg'] = 0.0
    df['goal_difference_trend'] = 0.0
    
    for idx, row in df.iterrows():
        home_team = row['Team 1']
        away_team = row['Team 2']
        current_date = row['Date']
        
        # Get historical matches for home team
        home_historical = df[
            (df['Date'] < current_date) &
            ((df['Team 1'] == home_team) | (df['Team 2'] == home_team))
        ]
        
        # Get historical matches for away team
        away_historical = df[
            (df['Date'] < current_date) &
            ((df['Team 1'] == away_team) | (df['Team 2'] == away_team))
        ]
        
        # Calculate home team statistics
        if len(home_historical) > 0:
            home_scored = []
            home_conceded = []
            
            for _, match in home_historical.iterrows():
                if match['Team 1'] == home_team:  # Playing at home
                    home_scored.append(match['home_goals'])
                    home_conceded.append(match['away_goals'])
                else:  # Playing away
                    home_scored.append(match['away_goals'])
                    home_conceded.append(match['home_goals'])
            
            df.loc[idx, 'home_goals_scored_avg'] = np.mean(home_scored)
            df.loc[idx, 'home_goals_conceded_avg'] = np.mean(home_conceded)
        
        # Calculate away team statistics
        if len(away_historical) > 0:
            away_scored = []
            away_conceded = []
            
            for _, match in away_historical.iterrows():
                if match['Team 1'] == away_team:  # Playing at home
                    away_scored.append(match['home_goals'])
                    away_conceded.append(match['away_goals'])
                else:  # Playing away
                    away_scored.append(match['away_goals'])
                    away_conceded.append(match['home_goals'])
            
            df.loc[idx, 'away_goals_scored_avg'] = np.mean(away_scored)
            df.loc[idx, 'away_goals_conceded_avg'] = np.mean(away_conceded)
        
        # Calculate goal difference trend
        home_gd = df.loc[idx, 'home_goals_scored_avg'] - df.loc[idx, 'home_goals_conceded_avg']
        away_gd = df.loc[idx, 'away_goals_scored_avg'] - df.loc[idx, 'away_goals_conceded_avg']
        df.loc[idx, 'goal_difference_trend'] = home_gd - away_gd
    
    return df


def create_rolling_averages(df: pd.DataFrame, columns: List[str], window: int = 10) -> pd.DataFrame:
    """
    Create rolling averages for specified columns.
    
    Args:
        df: DataFrame with match data
        columns: List of column names to calculate rolling averages for
        window: Window size for rolling average calculation
        
    Returns:
        DataFrame with additional rolling average columns
    """
    df = df.copy()
    
    # Convert date for proper sorting
    if df['Date'].dtype == 'object':
        df['Date'] = pd.to_datetime(df['Date'], format='%a %b %d %Y', errors='coerce')
    
    df = df.sort_values('Date')
    
    # For basic match data, we'll create synthetic statistics based on goals
    # In a real implementation, these would come from detailed match statistics
    if 'home_goals' not in df.columns:
        df['home_goals'] = df['FT'].str.split('[–-]').str[0].astype(int)
        df['away_goals'] = df['FT'].str.split('[–-]').str[1].astype(int)
    
    # Create synthetic statistics based on goals (for demonstration)
    # In practice, these would be actual match statistics
    df['home_shots'] = df['home_goals'] * 3 + np.random.randint(2, 8, len(df))
    df['away_shots'] = df['away_goals'] * 3 + np.random.randint(2, 8, len(df))
    df['home_possession'] = 50 + (df['home_goals'] - df['away_goals']) * 5 + np.random.randint(-10, 10, len(df))
    df['away_possession'] = 100 - df['home_possession']
    
    # Ensure possession is within valid range
    df['home_possession'] = df['home_possession'].clip(20, 80)
    df['away_possession'] = 100 - df['home_possession']
    
    # Calculate rolling averages for each team
    teams = pd.concat([df['Team 1'], df['Team 2']]).unique()
    
    # Initialize rolling average columns
    for col in columns:
        df[f'home_avg_{col}'] = 0.0
        df[f'away_avg_{col}'] = 0.0
    
    for team in teams:
        # Get all matches for this team
        team_matches = df[(df['Team 1'] == team) | (df['Team 2'] == team)].copy()
        
        if len(team_matches) == 0:
            continue
        
        # Calculate rolling averages for each column
        for col in columns:
            if col in team_matches.columns:
                # Create team-specific values (home when playing at home, away when playing away)
                team_values = []
                for _, match in team_matches.iterrows():
                    if match['Team 1'] == team:  # Playing at home
                        if f'home_{col}' in team_matches.columns:
                            team_values.append(match[f'home_{col}'])
                        else:
                            team_values.append(match[col])
                    else:  # Playing away
                        if f'away_{col}' in team_matches.columns:
                            team_values.append(match[f'away_{col}'])
                        else:
                            team_values.append(match[col])
                
                # Calculate rolling average
                team_matches[f'{team}_avg_{col}'] = pd.Series(team_values).rolling(window=window, min_periods=1).mean()
                
                # Map back to original dataframe
                for idx, match in team_matches.iterrows():
                    if match['Team 1'] == team:  # Team is playing at home
                        df.loc[idx, f'home_avg_{col}'] = match[f'{team}_avg_{col}']
                    else:  # Team is playing away
                        df.loc[idx, f'away_avg_{col}'] = match[f'{team}_avg_{col}']
    
    return df


def create_comprehensive_feature_vector(df: pd.DataFrame, 
                                      form_window: int = 5, 
                                      rolling_window: int = 10) -> pd.DataFrame:
    """
    Create a comprehensive feature vector by combining all feature engineering functions.
    
    Args:
        df: DataFrame with raw match data
        form_window: Window size for form calculation
        rolling_window: Window size for rolling averages
        
    Returns:
        DataFrame with all engineered features
    """
    # Apply all feature engineering functions in sequence
    df_features = df.copy()
    
    # Calculate team form
    df_features = calculate_team_form(df_features, window=form_window)
    
    # Compute home advantage metrics
    df_features = compute_home_advantage_metrics(df_features)
    
    # Create head-to-head features
    df_features = create_head_to_head_features(df_features)
    
    # Calculate goal statistics
    df_features = calculate_goal_statistics(df_features)
    
    # Create rolling averages for key metrics
    rolling_columns = ['shots', 'possession']
    df_features = create_rolling_averages(df_features, rolling_columns, window=rolling_window)
    
    # Create additional derived features
    df_features['form_difference'] = df_features['home_form'] - df_features['away_form']
    df_features['h2h_total_matches'] = (df_features['h2h_home_wins'] + 
                                       df_features['h2h_away_wins'] + 
                                       df_features['h2h_draws'])
    
    # Calculate home win percentage in head-to-head
    df_features['h2h_home_win_pct'] = np.where(
        df_features['h2h_total_matches'] > 0,
        df_features['h2h_home_wins'] / df_features['h2h_total_matches'],
        0.5  # Default to 50% if no historical data
    )
    
    return df_features


def get_feature_columns() -> List[str]:
    """
    Get the list of feature columns that should be used for model training.
    
    Returns:
        List of feature column names
    """
    return [
        'home_form',
        'away_form',
        'form_difference',
        'home_advantage_goals',
        'home_advantage_wins',
        'h2h_home_wins',
        'h2h_away_wins',
        'h2h_draws',
        'h2h_home_win_pct',
        'home_goals_scored_avg',
        'home_goals_conceded_avg',
        'away_goals_scored_avg',
        'away_goals_conceded_avg',
        'goal_difference_trend',
        'home_avg_shots',
        'away_avg_shots',
        'home_avg_possession',
        'away_avg_possession'
    ]


def prepare_target_variable(df: pd.DataFrame) -> pd.DataFrame:
    """
    Prepare the target variable for classification.
    
    Args:
        df: DataFrame with match data including home_goals and away_goals
        
    Returns:
        DataFrame with target variable added
    """
    df = df.copy()
    
    if 'home_goals' not in df.columns:
        df['home_goals'] = df['FT'].str.split('[–-]').str[0].astype(int)
        df['away_goals'] = df['FT'].str.split('[–-]').str[1].astype(int)
    
    # Create target variable: 0 = Away Win, 1 = Draw, 2 = Home Win
    df['target'] = np.where(df['home_goals'] > df['away_goals'], 2,  # Home Win
                           np.where(df['home_goals'] == df['away_goals'], 1, 0))  # Draw or Away Win
    
    return df