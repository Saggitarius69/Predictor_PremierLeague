"""
Model Training Script for Premier League Match Prediction
Trains and evaluates Logistic Regression, SVM, and Random Forest
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, classification_report, 
                             confusion_matrix, precision_recall_fscore_support)
from sklearn.model_selection import cross_val_score
import joblib
import os
from datetime import datetime

# Import preprocessing utilities
import sys
sys.path.append('utils')
from preprocessing import preprocess_football_data


class ModelTrainer:
    """
    Train and evaluate multiple ML models
    """
    
    def __init__(self):
        self.models = {}
        self.results = {}
        self.best_model = None
        
    def initialize_models(self):
        """Initialize all three models"""
        print("\nInitializing models...")
        
        # 1. Logistic Regression
        self.models['Logistic Regression'] = LogisticRegression(
            solver='lbfgs',
            max_iter=1000,
            random_state=42
        )
        print("  ✓ Logistic Regression initialized")
        
        # 2. Support Vector Machine
        self.models['SVM'] = SVC(
            kernel='rbf',
            C=1.0,
            gamma='scale',
            random_state=42,
            probability=True  # Enable probability estimates
        )
        print("  ✓ SVM initialized")
        
        # 3. Random Forest
        self.models['Random Forest'] = RandomForestClassifier(
            n_estimators=100,
            max_depth=None,
            min_samples_split=2,
            min_samples_leaf=1,
            random_state=42
        )
        print("  ✓ Random Forest initialized")
        
    def train_model(self, name, model, X_train, y_train):
        """Train a single model"""
        print(f"\nTraining {name}...")
        model.fit(X_train, y_train)
        print(f"  ✓ {name} trained successfully")
        return model
    
    def evaluate_model(self, name, model, X_test, y_test):
        """Evaluate a trained model"""
        print(f"\nEvaluating {name}...")
        
        # Make predictions
        y_pred = model.predict(X_test)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, y_pred, average='weighted'
        )
        
        # Confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        
        # Store results
        self.results[name] = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'confusion_matrix': cm,
            'predictions': y_pred
        }
        
        # Print results
        print(f"\n  Results for {name}:")
        print(f"    Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
        print(f"    Precision: {precision:.4f}")
        print(f"    Recall:    {recall:.4f}")
        print(f"    F1-Score:  {f1:.4f}")
        
        return self.results[name]
    
    def cross_validate(self, name, model, X_train, y_train, cv=5):
        """Perform cross-validation"""
        print(f"\nCross-validating {name} (CV={cv})...")
        
        scores = cross_val_score(model, X_train, y_train, cv=cv, scoring='accuracy')
        
        print(f"  CV Scores: {scores}")
        print(f"  Mean: {scores.mean():.4f} (+/- {scores.std() * 2:.4f})")
        
        self.results[name]['cv_scores'] = scores
        self.results[name]['cv_mean'] = scores.mean()
        self.results[name]['cv_std'] = scores.std()
        
    def compare_models(self):
        """Compare all models and select the best"""
        print("\n" + "="*60)
        print("MODEL COMPARISON")
        print("="*60)
        
        comparison_df = pd.DataFrame({
            'Model': list(self.results.keys()),
            'Accuracy': [self.results[m]['accuracy'] for m in self.results],
            'Precision': [self.results[m]['precision'] for m in self.results],
            'Recall': [self.results[m]['recall'] for m in self.results],
            'F1-Score': [self.results[m]['f1_score'] for m in self.results]
        })
        
        comparison_df = comparison_df.sort_values('Accuracy', ascending=False)
        print("\n", comparison_df.to_string(index=False))
        
        # Store comparison dataframe for later use
        self.comparison_df = comparison_df
        
        # Determine best model
        best_model_name = comparison_df.iloc[0]['Model']
        self.best_model = best_model_name
        
        print(f"\n🏆 Best Model: {best_model_name}")
        print(f"   Accuracy: {self.results[best_model_name]['accuracy']:.4f}")
        
        return comparison_df
    
    def plot_confusion_matrices(self, output_dir='visualizations'):
        """
        Generate and save confusion matrices for all three algorithms as high-resolution PNG images
        Implements Requirements 3.1 and 3.2: Generate and save confusion matrices
        """
        print(f"\nGenerating confusion matrix plots in '{output_dir}' directory...")
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        # Create individual confusion matrices
        class_names = ['Home Win', 'Draw', 'Away Win']
        
        for name, results in self.results.items():
            cm = results['confusion_matrix']
            
            # Create individual plot
            plt.figure(figsize=(8, 6))
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                       xticklabels=class_names, yticklabels=class_names)
            plt.title(f'{name} - Confusion Matrix\nAccuracy: {results["accuracy"]:.2%}')
            plt.ylabel('True Label')
            plt.xlabel('Predicted Label')
            
            # Save with descriptive filename (Requirement 3.5)
            filename = f"confusion_matrix_{name.lower().replace(' ', '_')}.png"
            filepath = os.path.join(output_dir, filename)
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"  ✓ Saved {name} confusion matrix to {filepath}")
            plt.close()
        
        # Create combined confusion matrices plot
        fig, axes = plt.subplots(1, 3, figsize=(15, 4))
        
        for idx, (name, results) in enumerate(self.results.items()):
            cm = results['confusion_matrix']
            
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                       xticklabels=class_names, yticklabels=class_names,
                       ax=axes[idx])
            axes[idx].set_title(f'{name}\nAccuracy: {results["accuracy"]:.2%}')
            axes[idx].set_ylabel('True Label')
            axes[idx].set_xlabel('Predicted Label')
        
        plt.tight_layout()
        combined_filepath = os.path.join(output_dir, 'confusion_matrices_combined.png')
        plt.savefig(combined_filepath, dpi=300, bbox_inches='tight')
        print(f"  ✓ Saved combined confusion matrices to {combined_filepath}")
        plt.close()
    
    def plot_model_comparison(self, output_dir='visualizations'):
        """
        Create bar charts comparing accuracy, precision, recall, and F1-score
        Implements Requirement 3.3: Model comparison bar charts
        """
        print(f"\nGenerating model comparison plots in '{output_dir}' directory...")
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        metrics = ['accuracy', 'precision', 'recall', 'f1_score']
        model_names = list(self.results.keys())
        
        # Create main comparison chart
        fig, ax = plt.subplots(figsize=(12, 8))
        
        x = np.arange(len(model_names))
        width = 0.2
        
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
        
        for idx, metric in enumerate(metrics):
            values = [self.results[m][metric] for m in model_names]
            bars = ax.bar(x + idx*width, values, width, 
                         label=metric.replace('_', ' ').title(),
                         color=colors[idx], alpha=0.8)
            
            # Add value labels on bars
            for bar, value in zip(bars, values):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                       f'{value:.3f}', ha='center', va='bottom', fontsize=9)
        
        ax.set_xlabel('Models', fontsize=12)
        ax.set_ylabel('Score', fontsize=12)
        ax.set_title('Model Performance Comparison', fontsize=14, fontweight='bold')
        ax.set_xticks(x + width * 1.5)
        ax.set_xticklabels(model_names)
        ax.legend(loc='upper left')
        ax.set_ylim([0, 1.1])
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        comparison_filepath = os.path.join(output_dir, 'model_comparison_metrics.png')
        plt.savefig(comparison_filepath, dpi=300, bbox_inches='tight')
        print(f"  ✓ Saved model comparison chart to {comparison_filepath}")
        plt.close()
        
        # Create individual metric comparison charts
        for metric in metrics:
            plt.figure(figsize=(10, 6))
            values = [self.results[m][metric] for m in model_names]
            
            bars = plt.bar(model_names, values, color=['#1f77b4', '#ff7f0e', '#2ca02c'], alpha=0.8)
            
            # Add value labels
            for bar, value in zip(bars, values):
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                        f'{value:.3f}', ha='center', va='bottom', fontsize=11)
            
            plt.xlabel('Models', fontsize=12)
            plt.ylabel(metric.replace('_', ' ').title(), fontsize=12)
            plt.title(f'{metric.replace("_", " ").title()} Comparison', fontsize=14, fontweight='bold')
            plt.ylim([0, max(values) * 1.15])
            plt.grid(True, alpha=0.3)
            
            # Save with descriptive filename (Requirement 3.5)
            metric_filepath = os.path.join(output_dir, f'comparison_{metric}.png')
            plt.savefig(metric_filepath, dpi=300, bbox_inches='tight')
            print(f"  ✓ Saved {metric} comparison to {metric_filepath}")
            plt.close()
    
    def get_feature_importance(self, model_name, feature_names, output_dir='visualizations'):
        """
        Extract and visualize feature importance rankings for Random Forest
        Implements Requirement 3.4: Feature importance visualization
        """
        if model_name == 'Random Forest':
            print(f"\nExtracting feature importance for {model_name}...")
            
            # Create output directory
            os.makedirs(output_dir, exist_ok=True)
            
            model = self.models[model_name]
            importances = model.feature_importances_
            
            # Create DataFrame
            feature_imp_df = pd.DataFrame({
                'Feature': feature_names,
                'Importance': importances
            }).sort_values('Importance', ascending=False)
            
            print("\nTop 10 Most Important Features:")
            print(feature_imp_df.head(10).to_string(index=False))
            
            # Store feature importance in results
            self.results[model_name]['feature_importance'] = feature_imp_df
            
            # Create horizontal bar plot
            plt.figure(figsize=(12, 8))
            top_features = feature_imp_df.head(15)
            
            bars = plt.barh(range(len(top_features)), top_features['Importance'], 
                           color='skyblue', alpha=0.8)
            
            # Add value labels
            for i, (bar, value) in enumerate(zip(bars, top_features['Importance'])):
                plt.text(value + 0.001, bar.get_y() + bar.get_height()/2, 
                        f'{value:.3f}', va='center', fontsize=9)
            
            plt.yticks(range(len(top_features)), top_features['Feature'])
            plt.xlabel('Importance Score', fontsize=12)
            plt.ylabel('Features', fontsize=12)
            plt.title('Top 15 Feature Importances (Random Forest)', fontsize=14, fontweight='bold')
            plt.grid(True, alpha=0.3, axis='x')
            plt.gca().invert_yaxis()
            
            plt.tight_layout()
            
            # Save with descriptive filename (Requirement 3.5)
            importance_filepath = os.path.join(output_dir, 'feature_importance_random_forest.png')
            plt.savefig(importance_filepath, dpi=300, bbox_inches='tight')
            print(f"  ✓ Saved feature importance plot to {importance_filepath}")
            plt.close()
            
            # Create a pie chart for top 10 features
            plt.figure(figsize=(10, 8))
            top_10 = feature_imp_df.head(10)
            others_importance = feature_imp_df.iloc[10:]['Importance'].sum()
            
            # Prepare data for pie chart
            pie_data = list(top_10['Importance']) + [others_importance] if others_importance > 0 else list(top_10['Importance'])
            pie_labels = list(top_10['Feature']) + ['Others'] if others_importance > 0 else list(top_10['Feature'])
            
            plt.pie(pie_data, labels=pie_labels, autopct='%1.1f%%', startangle=90)
            plt.title('Feature Importance Distribution (Random Forest)', fontsize=14, fontweight='bold')
            plt.axis('equal')
            
            pie_filepath = os.path.join(output_dir, 'feature_importance_pie_chart.png')
            plt.savefig(pie_filepath, dpi=300, bbox_inches='tight')
            print(f"  ✓ Saved feature importance pie chart to {pie_filepath}")
            plt.close()
            
            return feature_imp_df
        else:
            print(f"Feature importance not available for {model_name}")
            return None
    
    def save_models(self, output_dir='models'):
        """
        Save all trained models using joblib with consistent naming conventions
        Implements Requirement 2.8: Model persistence with consistent naming
        """
        print(f"\nSaving models to '{output_dir}' directory...")
        
        os.makedirs(output_dir, exist_ok=True)
        
        # Save models with consistent naming convention
        for name, model in self.models.items():
            filename = f"{name.lower().replace(' ', '_')}_model.pkl"
            filepath = os.path.join(output_dir, filename)
            joblib.dump(model, filepath)
            print(f"  ✓ Saved {name} to {filepath}")
        
        # Save training results and metrics as pickle files (Requirement 3.7)
        results_file = os.path.join(output_dir, 'training_results.pkl')
        joblib.dump(self.results, results_file)
        print(f"  ✓ Saved training results to {results_file}")
        
        # Save model comparison data
        if hasattr(self, 'comparison_df'):
            comparison_file = os.path.join(output_dir, 'model_comparison.pkl')
            joblib.dump(self.comparison_df, comparison_file)
            print(f"  ✓ Saved model comparison data to {comparison_file}")
        
        # Save metadata about the training session
        metadata = {
            'timestamp': datetime.now().isoformat(),
            'best_model': self.best_model,
            'model_names': list(self.models.keys()),
            'feature_count': len(self.results[list(self.results.keys())[0]].get('feature_names', [])) if self.results else 0
        }
        metadata_file = os.path.join(output_dir, 'training_metadata.pkl')
        joblib.dump(metadata, metadata_file)
        print(f"  ✓ Saved training metadata to {metadata_file}")
    
    @staticmethod
    def verify_model_files(model_dir='models'):
        """
        Verify model file integrity before loading
        Implements Requirement 8.3: Model file integrity verification
        """
        print(f"\nVerifying model files in '{model_dir}' directory...")
        
        expected_files = [
            'logistic_regression_model.pkl',
            'svm_model.pkl', 
            'random_forest_model.pkl',
            'preprocessor.pkl'
        ]
        
        missing_files = []
        corrupted_files = []
        
        for filename in expected_files:
            filepath = os.path.join(model_dir, filename)
            
            # Check if file exists
            if not os.path.exists(filepath):
                missing_files.append(filename)
                continue
            
            # Check if file can be loaded
            try:
                joblib.load(filepath)
                print(f"  ✓ {filename} - OK")
            except Exception as e:
                corrupted_files.append((filename, str(e)))
                print(f"  ❌ {filename} - CORRUPTED: {str(e)}")
        
        # Report missing files
        if missing_files:
            print(f"\n⚠ Missing files: {missing_files}")
        
        # Report corrupted files
        if corrupted_files:
            print(f"\n❌ Corrupted files: {[f[0] for f in corrupted_files]}")
        
        # Return verification status
        verification_passed = len(missing_files) == 0 and len(corrupted_files) == 0
        
        if verification_passed:
            print("  ✓ All model files verified successfully")
        else:
            print("  ❌ Model file verification failed")
        
        return {
            'passed': verification_passed,
            'missing_files': missing_files,
            'corrupted_files': corrupted_files
        }
        
    def generate_report(self, y_test, output_dir='reports'):
        """
        Generate detailed classification reports for each model
        Implements Requirement 3.6: Detailed classification reports
        """
        print(f"\nGenerating detailed classification reports in '{output_dir}' directory...")
        
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        print("\n" + "="*60)
        print("DETAILED CLASSIFICATION REPORTS")
        print("="*60)
        
        class_names = ['Home Win', 'Draw', 'Away Win']
        
        # Generate reports for each model
        for name in self.results:
            print(f"\n{name}:")
            print("-" * 50)
            y_pred = self.results[name]['predictions']
            
            # Generate and print classification report
            report = classification_report(y_test, y_pred, target_names=class_names)
            print(report)
            
            # Save individual classification report to file
            report_filename = f"classification_report_{name.lower().replace(' ', '_')}.txt"
            report_filepath = os.path.join(output_dir, report_filename)
            
            with open(report_filepath, 'w') as f:
                f.write(f"Classification Report: {name}\n")
                f.write("=" * 50 + "\n\n")
                f.write(report)
                f.write(f"\n\nModel Metrics:\n")
                f.write(f"Accuracy: {self.results[name]['accuracy']:.4f}\n")
                f.write(f"Precision: {self.results[name]['precision']:.4f}\n")
                f.write(f"Recall: {self.results[name]['recall']:.4f}\n")
                f.write(f"F1-Score: {self.results[name]['f1_score']:.4f}\n")
                
                if 'cv_scores' in self.results[name]:
                    f.write(f"\nCross-Validation Results:\n")
                    f.write(f"CV Scores: {self.results[name]['cv_scores']}\n")
                    f.write(f"CV Mean: {self.results[name]['cv_mean']:.4f}\n")
                    f.write(f"CV Std: {self.results[name]['cv_std']:.4f}\n")
            
            print(f"  ✓ Saved {name} report to {report_filepath}")
        
        # Generate combined summary report
        summary_filepath = os.path.join(output_dir, 'model_comparison_summary.txt')
        with open(summary_filepath, 'w') as f:
            f.write("Premier League Match Prediction - Model Comparison Summary\n")
            f.write("=" * 60 + "\n\n")
            
            # Write comparison table
            if hasattr(self, 'comparison_df'):
                f.write("Model Performance Comparison:\n")
                f.write("-" * 30 + "\n")
                f.write(self.comparison_df.to_string(index=False))
                f.write(f"\n\nBest Model: {self.best_model}\n")
                f.write(f"Best Accuracy: {self.results[self.best_model]['accuracy']:.4f}\n\n")
            
            # Write detailed results for each model
            for name, results in self.results.items():
                f.write(f"\n{name} Detailed Results:\n")
                f.write("-" * 30 + "\n")
                f.write(f"Accuracy: {results['accuracy']:.4f}\n")
                f.write(f"Precision: {results['precision']:.4f}\n")
                f.write(f"Recall: {results['recall']:.4f}\n")
                f.write(f"F1-Score: {results['f1_score']:.4f}\n")
                
                if 'cv_scores' in results:
                    f.write(f"CV Mean: {results['cv_mean']:.4f} (+/- {results['cv_std'] * 2:.4f})\n")
        
        print(f"  ✓ Saved summary report to {summary_filepath}")
        
        return output_dir


def main():
    """Main training pipeline"""
    print("="*60)
    print("PREMIER LEAGUE MATCH PREDICTION - MODEL TRAINING")
    print("="*60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Step 1: Preprocess data
    print("\n" + "="*60)
    print("STEP 1: DATA PREPROCESSING")
    print("="*60)
    
    data_path = 'data/enhanced_sample_data.csv'  # Use generated enhanced sample data
    X_train, X_test, y_train, y_test, preprocessor = preprocess_football_data(
        data_path, test_size=0.2, random_state=42
    )
    
    # Step 2: Initialize trainer
    print("\n" + "="*60)
    print("STEP 2: MODEL INITIALIZATION")
    print("="*60)
    
    trainer = ModelTrainer()
    trainer.initialize_models()
    
    # Step 3: Train all models
    print("\n" + "="*60)
    print("STEP 3: MODEL TRAINING")
    print("="*60)
    
    for name, model in trainer.models.items():
        trainer.train_model(name, model, X_train, y_train)
    
    # Step 4: Evaluate all models
    print("\n" + "="*60)
    print("STEP 4: MODEL EVALUATION")
    print("="*60)
    
    for name, model in trainer.models.items():
        trainer.evaluate_model(name, model, X_test, y_test)
        trainer.cross_validate(name, model, X_train, y_train)
    
    # Step 5: Compare models
    print("\n" + "="*60)
    print("STEP 5: MODEL COMPARISON")
    print("="*60)
    
    comparison_df = trainer.compare_models()
    
    # Step 6: Visualizations
    print("\n" + "="*60)
    print("STEP 6: GENERATING VISUALIZATIONS")
    print("="*60)
    
    # Create visualizations directory
    viz_dir = 'visualizations'
    os.makedirs(viz_dir, exist_ok=True)
    
    trainer.plot_confusion_matrices(viz_dir)
    trainer.plot_model_comparison(viz_dir)
    trainer.get_feature_importance('Random Forest', preprocessor.get_feature_names(), viz_dir)
    
    # Step 7: Generate detailed reports
    reports_dir = 'reports'
    trainer.generate_report(y_test, reports_dir)
    
    # Step 8: Save models and results
    print("\n" + "="*60)
    print("STEP 8: SAVING MODELS AND RESULTS")
    print("="*60)
    
    trainer.save_models()
    
    # Save preprocessor
    joblib.dump(preprocessor, 'models/preprocessor.pkl')
    print("  ✓ Saved preprocessor to models/preprocessor.pkl")
    
    # Step 9: Verify saved models
    print("\n" + "="*60)
    print("STEP 9: VERIFYING SAVED MODELS")
    print("="*60)
    
    verification_result = ModelTrainer.verify_model_files()
    if not verification_result['passed']:
        print("⚠ Warning: Some model files failed verification")
    
    print("\n" + "="*60)
    print("✓ TRAINING PIPELINE COMPLETE")
    print("="*60)
    print(f"Finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\nBest Model: {trainer.best_model}")
    print(f"Best Accuracy: {trainer.results[trainer.best_model]['accuracy']:.2%}")
    print("\nFiles generated:")
    print("  Visualizations:")
    print("    - visualizations/confusion_matrix_*.png")
    print("    - visualizations/confusion_matrices_combined.png")
    print("    - visualizations/model_comparison_metrics.png")
    print("    - visualizations/comparison_*.png")
    print("    - visualizations/feature_importance_random_forest.png")
    print("    - visualizations/feature_importance_pie_chart.png")
    print("  Reports:")
    print("    - reports/classification_report_*.txt")
    print("    - reports/model_comparison_summary.txt")
    print("  Models:")
    print("    - models/*.pkl")


if __name__ == "__main__":
    main()