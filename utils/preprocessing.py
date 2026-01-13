"""
Preprocessing utilities for Premier League match prediction
Handles data cleaning, feature engineering, and preparation
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import os
import warnings
warnings.filterwarnings('ignore')

class FootballDataPreprocessor:
    """
    A comprehensive preprocessor for football match data
    Handles data loading, cleaning, missing value imputation, categorical encoding,
    and feature standardization according to requirements 1.1-1.6
    """
    
    def __init__(self):
        self.label_encoders = {}  # Store multiple label encoders
        self.scaler = StandardScaler()
        self.feature_columns = None
        self.target_mapping = None
        self.is_fitted = False
        
    def load_and_clean_data(self, file_path):
        """
        Load data from CSV and perform initial validation and cleaning
        
        Args:
            file_path: Path to CSV file
            
        Returns:
            Cleaned DataFrame
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If required columns are missing
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Data file not found: {file_path}")
            
        print(f"Loading data from: {file_path}")
        
        try:
            df = pd.read_csv(file_path)
        except Exception as e:
            raise ValueError(f"Error reading CSV file: {str(e)}")
        
        print(f"Initial shape: {df.shape}")
        
        # Validate data structure
        self._validate_data_structure(df)
        
        # Remove duplicates
        initial_rows = len(df)
        df = df.drop_duplicates()
        duplicates_removed = initial_rows - len(df)
        if duplicates_removed > 0:
            print(f"Removed {duplicates_removed} duplicate records")
        
        print(f"After cleaning: {df.shape}")
        return df
    
    def _validate_data_structure(self, df):
        """
        Validate that the DataFrame has the expected structure
        
        Args:
            df: Input DataFrame
            
        Raises:
            ValueError: If required columns are missing
        """
        required_columns = ['Date', 'Team 1', 'Team 2', 'FT']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            raise ValueError(f"Missing required columns: {missing_columns}")
        
        print("✓ Data structure validation passed")
    
    def handle_missing_values(self, df):
        """
        Handle missing values using median imputation for numeric columns
        and mode imputation for categorical columns (Requirement 1.2)
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with missing values handled
        """
        print("\nHandling missing values...")
        
        # Check for missing values
        missing_summary = df.isnull().sum()
        total_missing = missing_summary.sum()
        
        if total_missing == 0:
            print("✓ No missing values found")
            return df
        
        print(f"Found {total_missing} missing values across {(missing_summary > 0).sum()} columns")
        
        # Handle numeric columns with median imputation
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            missing_count = df[col].isnull().sum()
            if missing_count > 0:
                median_value = df[col].median()
                df[col].fillna(median_value, inplace=True)
                print(f"  ✓ Filled {missing_count} missing values in '{col}' with median: {median_value}")
        
        # Handle categorical columns with mode imputation
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            missing_count = df[col].isnull().sum()
            if missing_count > 0:
                if len(df[col].dropna()) > 0:  # Check if there are non-null values
                    mode_value = df[col].mode()[0]
                    df[col].fillna(mode_value, inplace=True)
                    print(f"  ✓ Filled {missing_count} missing values in '{col}' with mode: '{mode_value}'")
                else:
                    # If all values are null, fill with a default
                    df[col].fillna('Unknown', inplace=True)
                    print(f"  ✓ Filled {missing_count} missing values in '{col}' with default: 'Unknown'")
        
        # Verify no missing values remain
        remaining_missing = df.isnull().sum().sum()
        if remaining_missing == 0:
            print("✓ All missing values successfully handled")
        else:
            print(f"⚠ Warning: {remaining_missing} missing values still remain")
        
        return df
    
    def encode_categorical_variables(self, df):
        """
        Encode categorical variables into numerical format (Requirement 1.4)
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with encoded categorical variables
        """
        print("\nEncoding categorical variables...")
        
        # Parse and standardize the score format
        df = self._parse_match_results(df)
        
        # Encode team names
        team_columns = ['Team 1', 'Team 2']
        for col in team_columns:
            if col in df.columns:
                if col not in self.label_encoders:
                    self.label_encoders[col] = LabelEncoder()
                
                # Fit and transform
                df[f'{col}_encoded'] = self.label_encoders[col].fit_transform(df[col])
                unique_teams = len(self.label_encoders[col].classes_)
                print(f"  ✓ Encoded '{col}': {unique_teams} unique teams")
        
        # Create target variable from match results
        if 'home_goals' in df.columns and 'away_goals' in df.columns:
            df['result'] = df.apply(self._determine_result, axis=1)
            
            # Encode target variable
            if 'target_encoder' not in self.label_encoders:
                self.label_encoders['target_encoder'] = LabelEncoder()
            
            df['target'] = self.label_encoders['target_encoder'].fit_transform(df['result'])
            
            # Store target mapping for reference
            self.target_mapping = dict(zip(
                self.label_encoders['target_encoder'].classes_,
                self.label_encoders['target_encoder'].transform(self.label_encoders['target_encoder'].classes_)
            ))
            
            print(f"  ✓ Created target variable with mapping: {self.target_mapping}")
        
        return df
    
    def _parse_match_results(self, df):
        """
        Parse the FT (Full Time) column to extract home and away goals
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with parsed goals
        """
        print("  Parsing match results...")
        
        def parse_score(score_str):
            """Parse score string like '2-1' or '0–3' into home and away goals"""
            if pd.isna(score_str):
                return np.nan, np.nan
            
            # Handle different dash types
            score_str = str(score_str).replace('–', '-').replace('—', '-')
            
            try:
                parts = score_str.split('-')
                if len(parts) == 2:
                    home_goals = int(parts[0].strip())
                    away_goals = int(parts[1].strip())
                    return home_goals, away_goals
                else:
                    return np.nan, np.nan
            except (ValueError, AttributeError):
                return np.nan, np.nan
        
        # Parse scores
        df[['home_goals', 'away_goals']] = df['FT'].apply(
            lambda x: pd.Series(parse_score(x))
        )
        
        # Convert to integers, handling NaN values
        df['home_goals'] = pd.to_numeric(df['home_goals'], errors='coerce')
        df['away_goals'] = pd.to_numeric(df['away_goals'], errors='coerce')
        
        parsed_count = df[['home_goals', 'away_goals']].notna().all(axis=1).sum()
        print(f"    ✓ Successfully parsed {parsed_count} match results")
        
        return df
    
    def _determine_result(self, row):
        """
        Determine match result (Home Win, Draw, Away Win)
        
        Args:
            row: DataFrame row with home_goals and away_goals
            
        Returns:
            Result string
        """
        if pd.isna(row['home_goals']) or pd.isna(row['away_goals']):
            return 'Unknown'
        
        if row['home_goals'] > row['away_goals']:
            return 'Home Win'
        elif row['home_goals'] < row['away_goals']:
            return 'Away Win'
        else:
            return 'Draw'
    
    def create_feature_target_split(self, df):
        """
        Create feature matrix and target vector from processed data (Requirement 1.3)
        
        Args:
            df: Processed DataFrame
            
        Returns:
            tuple: (X, y) where X is feature matrix and y is target vector
        """
        print("\nCreating feature-target split...")
        
        # Define feature columns (encoded teams and derived features)
        feature_cols = []
        
        # Add encoded team columns
        if 'Team 1_encoded' in df.columns:
            feature_cols.append('Team 1_encoded')
        if 'Team 2_encoded' in df.columns:
            feature_cols.append('Team 2_encoded')
        
        # Add goal-based features
        if 'home_goals' in df.columns and 'away_goals' in df.columns:
            # Create additional features from goals
            df['goal_difference'] = df['home_goals'] - df['away_goals']
            df['total_goals'] = df['home_goals'] + df['away_goals']
            df['home_goals_ratio'] = df['home_goals'] / (df['total_goals'] + 1)  # +1 to avoid division by zero
            
            feature_cols.extend(['goal_difference', 'total_goals', 'home_goals_ratio'])
        
        # Add any other numeric features
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        additional_features = [col for col in numeric_cols 
                             if col not in feature_cols + ['target', 'home_goals', 'away_goals']]
        feature_cols.extend(additional_features)
        
        # Remove any columns that don't exist
        feature_cols = [col for col in feature_cols if col in df.columns]
        
        if not feature_cols:
            raise ValueError("No valid feature columns found")
        
        # Create feature matrix
        X = df[feature_cols].copy()
        
        # Create target vector
        if 'target' in df.columns:
            y = df['target'].copy()
        else:
            raise ValueError("Target variable not found. Ensure categorical encoding was performed.")
        
        # Store feature column names
        self.feature_columns = feature_cols
        
        print(f"  ✓ Created feature matrix: {X.shape}")
        print(f"  ✓ Created target vector: {y.shape}")
        print(f"  ✓ Features: {feature_cols}")
        
        return X, y
    
    def standardize_features(self, X_train, X_test=None):
        """
        Standardize features using StandardScaler (Requirement 1.6)
        
        Args:
            X_train: Training feature matrix
            X_test: Test feature matrix (optional)
            
        Returns:
            Standardized feature matrices
        """
        print("\nStandardizing features...")
        
        # Fit scaler on training data
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        # Calculate and display scaling statistics
        feature_means = self.scaler.mean_
        feature_stds = self.scaler.scale_
        
        print(f"  ✓ Training features standardized: {X_train_scaled.shape}")
        print(f"  ✓ Feature means: min={feature_means.min():.3f}, max={feature_means.max():.3f}")
        print(f"  ✓ Feature stds: min={feature_stds.min():.3f}, max={feature_stds.max():.3f}")
        
        # Verify standardization (mean ≈ 0, std ≈ 1)
        scaled_means = np.mean(X_train_scaled, axis=0)
        scaled_stds = np.std(X_train_scaled, axis=0)
        
        mean_check = np.allclose(scaled_means, 0, atol=1e-10)
        std_check = np.allclose(scaled_stds, 1, atol=1e-10)
        
        if mean_check and std_check:
            print("  ✓ Standardization verification passed (mean≈0, std≈1)")
        else:
            print(f"  ⚠ Standardization check: mean_ok={mean_check}, std_ok={std_check}")
        
        self.is_fitted = True
        
        if X_test is not None:
            X_test_scaled = self.scaler.transform(X_test)
            print(f"  ✓ Test features standardized: {X_test_scaled.shape}")
            return X_train_scaled, X_test_scaled
        
        return X_train_scaled
    
    def create_train_test_split(self, X, y, test_size=0.2, random_state=42):
        """
        Split data into training and testing sets with 80-20 ratio (Requirement 1.7)
        
        Args:
            X: Feature matrix
            y: Target vector
            test_size: Proportion of test set (default 0.2 for 80-20 split)
            random_state: Random seed for reproducibility
            
        Returns:
            tuple: (X_train, X_test, y_train, y_test)
        """
        print(f"\nSplitting data (test_size={test_size})...")
        
        # Perform stratified split to maintain class distribution
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, 
            test_size=test_size, 
            random_state=random_state, 
            stratify=y
        )
        
        print(f"  ✓ Training set: {X_train.shape}")
        print(f"  ✓ Test set: {X_test.shape}")
        
        # Verify split ratio
        actual_test_ratio = len(X_test) / (len(X_train) + len(X_test))
        print(f"  ✓ Actual test ratio: {actual_test_ratio:.3f}")
        
        # Check class distribution
        train_dist = y_train.value_counts(normalize=True).sort_index()
        test_dist = y_test.value_counts(normalize=True).sort_index()
        
        print("  ✓ Class distribution maintained:")
        for class_val in train_dist.index:
            print(f"    Class {class_val}: Train={train_dist[class_val]:.3f}, Test={test_dist[class_val]:.3f}")
        
        return X_train, X_test, y_train, y_test
    
    def get_feature_names(self):
        """
        Return list of feature column names
        
        Returns:
            List of feature column names
        """
        return self.feature_columns if self.feature_columns else []
    
    def get_target_mapping(self):
        """
        Return target variable mapping
        
        Returns:
            Dictionary mapping class names to encoded values
        """
        return self.target_mapping if self.target_mapping else {}
    
    def transform_new_data(self, df):
        """
        Transform new data using fitted preprocessor
        
        Args:
            df: New data DataFrame
            
        Returns:
            Transformed feature matrix
        """
        if not self.is_fitted:
            raise ValueError("Preprocessor must be fitted before transforming new data")
        
        # Apply same preprocessing steps
        df_processed = self.handle_missing_values(df.copy())
        df_processed = self.encode_categorical_variables(df_processed)
        X, _ = self.create_feature_target_split(df_processed)
        X_scaled = self.scaler.transform(X)
        
        return X_scaled


def preprocess_football_data(file_path, test_size=0.2, random_state=42):
    """
    Complete preprocessing pipeline for football match data
    Implements requirements 1.1-1.7
    
    Args:
        file_path: Path to CSV data file
        test_size: Proportion of test set (default 0.2 for 80-20 split)
        random_state: Random seed for reproducibility
        
    Returns:
        tuple: (X_train_scaled, X_test_scaled, y_train, y_test, preprocessor)
    """
    print("="*70)
    print("PREMIER LEAGUE MATCH PREDICTION - DATA PREPROCESSING PIPELINE")
    print("="*70)
    
    # Initialize preprocessor
    preprocessor = FootballDataPreprocessor()
    
    try:
        # Step 1: Load and clean data (Requirement 1.1)
        df = preprocessor.load_and_clean_data(file_path)
        
        # Step 2: Handle missing values (Requirement 1.2)
        df = preprocessor.handle_missing_values(df)
        
        # Step 3: Encode categorical variables (Requirement 1.4)
        df = preprocessor.encode_categorical_variables(df)
        
        # Step 4: Create feature-target split (Requirement 1.3)
        X, y = preprocessor.create_feature_target_split(df)
        
        # Step 5: Create train-test split (Requirement 1.7)
        X_train, X_test, y_train, y_test = preprocessor.create_train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
        
        # Step 6: Standardize features (Requirement 1.6)
        X_train_scaled, X_test_scaled = preprocessor.standardize_features(X_train, X_test)
        
        print("\n" + "="*70)
        print("✓ PREPROCESSING PIPELINE COMPLETED SUCCESSFULLY")
        print("="*70)
        print(f"Training samples: {X_train_scaled.shape[0]}")
        print(f"Test samples: {X_test_scaled.shape[0]}")
        print(f"Features: {X_train_scaled.shape[1]}")
        print(f"Classes: {len(preprocessor.get_target_mapping())}")
        print(f"Target mapping: {preprocessor.get_target_mapping()}")
        print("="*70)
        
        return X_train_scaled, X_test_scaled, y_train, y_test, preprocessor
        
    except Exception as e:
        print(f"\n❌ PREPROCESSING FAILED: {str(e)}")
        raise


if __name__ == "__main__":
    # Test the preprocessor with sample data
    import glob
    
    print("Testing FootballDataPreprocessor...")
    
    # Find a sample data file
    data_files = glob.glob("data/england-master/2020s/2020-21/eng.1.csv")
    if not data_files:
        data_files = glob.glob("data/england-master/*/*/eng.1.csv")
    
    if data_files:
        sample_file = data_files[0]
        print(f"Using sample file: {sample_file}")
        
        try:
            # Test the complete pipeline
            X_train, X_test, y_train, y_test, preprocessor = preprocess_football_data(sample_file)
            
            print(f"\n✓ Pipeline test successful!")
            print(f"Feature names: {preprocessor.get_feature_names()}")
            print(f"Target mapping: {preprocessor.get_target_mapping()}")
            
        except Exception as e:
            print(f"❌ Pipeline test failed: {str(e)}")
    else:
        print("No sample data files found. Please ensure data files are available.")