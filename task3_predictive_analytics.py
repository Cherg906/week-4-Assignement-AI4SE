"""
Task 3: Predictive Analytics for Resource Allocation
Dataset: Breast Cancer Dataset
Goal: Predict issue priority (high/medium/low) using Random Forest
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score
from sklearn.metrics import precision_score, recall_score, roc_auc_score, roc_curve
import warnings
import joblib
warnings.filterwarnings('ignore')

# Set style for better visualization
plt.style.use('default')
sns.set_palette("husl")

def load_and_preprocess_data():
    """Load and preprocess the breast cancer dataset"""
    print("=== Loading and Preprocessing Data ===")
    
    # Load the breast cancer dataset
    cancer = load_breast_cancer()
    
    # Create DataFrame
    df = pd.DataFrame(cancer.data, columns=cancer.feature_names)
    df['target'] = cancer.target
    
    print(f"Dataset shape: {df.shape}")
    print(f"Feature names: {list(cancer.feature_names)[:5]}...")  # Show first 5
    print(f"Target names: {list(cancer.target_names)}")
    
    # Check for missing values
    print(f"Missing values: {df.isnull().sum().sum()}")
    
    return df, cancer

def create_priority_labels(df):
    """Create priority labels based on medical severity and resource allocation needs"""
    print("\n=== Creating Priority Labels ===")
    
    def assign_priority(row):
        """
        Create priority labels based on cancer characteristics
        High Priority: Malignant tumors with large radius and texture
        Medium Priority: Malignant tumors with moderate characteristics
        Low Priority: Benign tumors or early-stage malignant tumors
        """
        if row['target'] == 0:  # Malignant
            if row['mean radius'] > 15 or row['mean texture'] > 25:
                return 'High'
            elif row['mean radius'] > 12 or row['mean texture'] > 20:
                return 'Medium'
            else:
                return 'Low'
        else:  # Benign
            return 'Low'
    
    # Apply priority labeling
    df['priority'] = df.apply(assign_priority, axis=1)
    
    # Display priority distribution
    print("Priority Distribution:")
    print(df['priority'].value_counts())
    
    return df

def visualize_data(df):
    """Create visualizations for data understanding"""
    print("\n=== Data Visualization ===")
    
    # Priority distribution
    plt.figure(figsize=(10, 6))
    df['priority'].value_counts().plot(kind='bar', color=['#ff9999', '#66b3ff', '#99ff99'])
    plt.title('Priority Distribution')
    plt.xlabel('Priority Level')
    plt.ylabel('Count')
    plt.xticks(rotation=0)
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig('priority_distribution.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Feature correlation analysis
    plt.figure(figsize=(15, 10))
    correlation_matrix = df.corr()
    top_features = correlation_matrix['target'].abs().sort_values(ascending=False).head(11).index
    correlation_subset = df[top_features].corr()
    
    # Create heatmap
    sns.heatmap(correlation_subset, annot=True, cmap='coolwarm', center=0, 
                square=True, fmt='.2f', cbar_kws={'shrink': 0.8})
    plt.title('Feature Correlation Matrix (Top 10 Features)')
    plt.tight_layout()
    plt.savefig('correlation_matrix.png', dpi=300, bbox_inches='tight')
    plt.show()

def prepare_data(df):
    """Prepare data for modeling"""
    print("\n=== Data Preparation ===")
    
    # Split features and target
    X = df.drop(['target', 'priority'], axis=1)
    y = df['priority']
    
    # Encode target labels
    le = LabelEncoder()
    y_encoded = le.fit_transform(y)
    
    print(f"Encoded classes: {le.classes_}")
    print(f"Class mapping: {dict(zip(le.classes_, range(len(le.classes_))))}")
    
    # Split the dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )
    
    print(f"Training set shape: {X_train.shape}")
    print(f"Test set shape: {X_test.shape}")
    print(f"Training class distribution: {np.bincount(y_train)}")
    print(f"Test class distribution: {np.bincount(y_test)}")
    
    # Feature scaling
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    return X_train_scaled, X_test_scaled, y_train, y_test, le, scaler, X.columns

def train_random_forest(X_train, X_test, y_train, y_test):
    """Train and evaluate Random Forest model"""
    print("\n=== Training Random Forest Model ===")
    
    # Initialize Random Forest Classifier
    rf_classifier = RandomForestClassifier(
        n_estimators=100,
        random_state=42,
        class_weight='balanced',
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2
    )
    
    # Train the model
    print("Training Random Forest model...")
    rf_classifier.fit(X_train, y_train)
    print("Model training completed!")
    
    return rf_classifier

def evaluate_model(model, X_test, y_test, le):
    """Evaluate model performance"""
    print("\n=== Model Evaluation ===")
    
    # Make predictions
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)
    
    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='weighted')
    precision = precision_score(y_test, y_pred, average='weighted')
    recall = recall_score(y_test, y_pred, average='weighted')
    
    print("=== Model Performance Metrics ===")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"F1-Score (Weighted): {f1:.4f}")
    print(f"Precision (Weighted): {precision:.4f}")
    print(f"Recall (Weighted): {recall:.4f}")
    
    # Detailed classification report
    print("\n=== Detailed Classification Report ===")
    class_report = classification_report(
        y_test, y_pred, 
        target_names=le.classes_,
        digits=4
    )
    print(class_report)
    
    # Confusion Matrix
    plt.figure(figsize=(10, 8))
    cm = confusion_matrix(y_test, y_pred)
    
    # Create heatmap for confusion matrix
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=le.classes_, yticklabels=le.classes_)
    plt.title('Confusion Matrix')
    plt.xlabel('Predicted Priority')
    plt.ylabel('Actual Priority')
    plt.tight_layout()
    plt.savefig('confusion_matrix.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    return accuracy, f1, precision, recall, y_pred, y_pred_proba

def feature_importance_analysis(model, feature_names):
    """Analyze and visualize feature importance"""
    print("\n=== Feature Importance Analysis ===")
    
    # Feature importance analysis
    feature_importance = pd.DataFrame({
        'feature': feature_names,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    # Plot feature importance
    plt.figure(figsize=(12, 8))
    top_features = feature_importance.head(15)
    plt.barh(top_features['feature'], top_features['importance'], color='skyblue')
    plt.title('Top 15 Feature Importance')
    plt.xlabel('Importance Score')
    plt.gca().invert_yaxis()
    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig('feature_importance.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("Top 10 Most Important Features:")
    print(feature_importance.head(10))
    
    return feature_importance

def hyperparameter_tuning(X_train, y_train):
    """Perform hyperparameter tuning"""
    print("\n=== Hyperparameter Tuning ===")
    
    # Reduced parameter grid for faster execution
    param_grid = {
        'n_estimators': [50, 100, 200],
        'max_depth': [5, 10, 15, None],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4],
        'class_weight': ['balanced', None]
    }
    
    # Perform grid search
    print("Performing hyperparameter tuning...")
    grid_search = GridSearchCV(
        RandomForestClassifier(random_state=42),
        param_grid,
        cv=3,
        scoring='f1_weighted',
        n_jobs=-1,
        verbose=1
    )
    
    grid_search.fit(X_train, y_train)
    
    print(f"\nBest parameters: {grid_search.best_params_}")
    print(f"Best cross-validation score: {grid_search.best_score_:.4f}")
    
    return grid_search.best_estimator_, grid_search.best_score_, grid_search.best_params_

def cross_validation(model, X_train, y_train):
    """Perform cross-validation"""
    print("\n=== Cross-Validation ===")
    
    # Cross-validation for robust evaluation
    cv_scores = cross_val_score(
        model, X_train, y_train, 
        cv=5, scoring='f1_weighted'
    )
    
    print("=== Cross-Validation Results ===")
    print(f"CV F1-Scores: {cv_scores}")
    print(f"Mean CV F1-Score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
    print(f"CV Accuracy: {cross_val_score(model, X_train, y_train, cv=5, scoring='accuracy').mean():.4f}")
    
    return cv_scores

def generate_resource_allocation_recommendations(priority, confidence_score):
    """Generate resource allocation recommendations based on priority and confidence"""
    recommendations = {
        'High': {
            'medical_team': 'Senior oncologist + 2 specialists',
            'equipment': 'Advanced imaging + surgical suite',
            'timeline': 'Immediate (within 24 hours)',
            'follow_up': 'Daily monitoring for 2 weeks',
            'resources': 'Maximum allocation'
        },
        'Medium': {
            'medical_team': 'Oncologist + 1 specialist',
            'equipment': 'Standard imaging + consultation room',
            'timeline': 'Within 1 week',
            'follow_up': 'Weekly monitoring for 1 month',
            'resources': 'Moderate allocation'
        },
        'Low': {
            'medical_team': 'General practitioner + nurse',
            'equipment': 'Basic examination tools',
            'timeline': 'Within 2 weeks',
            'follow_up': 'Bi-weekly monitoring for 2 months',
            'resources': 'Standard allocation'
        }
    }
    
    base_recommendation = recommendations[priority]
    
    # Adjust based on confidence
    if confidence_score < 0.7:
        base_recommendation['additional_review'] = 'Required second opinion'
        base_recommendation['timeline'] = 'Extended by 50%'
    
    return base_recommendation

def demonstrate_predictions(model, X_test, y_test, le, scaler):
    """Demonstrate predictions with resource allocation recommendations"""
    print("\n=== Resource Allocation Recommendations ===")
    
    # Test recommendations on sample cases
    sample_indices = [0, 5, 10, 15, 20]
    sample_predictions = model.predict(X_test[sample_indices])
    sample_probabilities = model.predict_proba(X_test[sample_indices])
    
    for i, (idx, pred, probs) in enumerate(zip(sample_indices, sample_predictions, sample_probabilities)):
        priority = le.inverse_transform([pred])[0]
        confidence = np.max(probs)
        recommendation = generate_resource_allocation_recommendations(priority, confidence)
        
        print(f"\nCase {i+1}:")
        print(f"  Predicted Priority: {priority}")
        print(f"  Confidence: {confidence:.3f}")
        print(f"  Medical Team: {recommendation['medical_team']}")
        print(f"  Timeline: {recommendation['timeline']}")
        print(f"  Follow-up: {recommendation['follow_up']}")

def save_model_and_artifacts(model, scaler, le):
    """Save model and preprocessing objects"""
    print("\n=== Saving Model and Artifacts ===")
    
    # Save the model and preprocessing objects
    joblib.dump(model, 'priority_prediction_model.pkl')
    joblib.dump(scaler, 'feature_scaler.pkl')
    joblib.dump(le, 'label_encoder.pkl')
    
    print("Model and preprocessing objects saved successfully!")
    print("Files saved: priority_prediction_model.pkl, feature_scaler.pkl, label_encoder.pkl")

def main():
    """Main execution function"""
    print("=== Predictive Analytics for Resource Allocation ===")
    print("Dataset: Breast Cancer Dataset")
    print("Model: Random Forest Classifier")
    print("Goal: Predict issue priority (high/medium/low)")
    
    # Load and preprocess data
    df, cancer = load_and_preprocess_data()
    df = create_priority_labels(df)
    visualize_data(df)
    
    # Prepare data for modeling
    X_train, X_test, y_train, y_test, le, scaler, feature_names = prepare_data(df)
    
    # Train initial model
    initial_model = train_random_forest(X_train, X_test, y_train, y_test)
    
    # Evaluate initial model
    accuracy, f1, precision, recall, y_pred, y_pred_proba = evaluate_model(initial_model, X_test, y_test, le)
    
    # Feature importance analysis
    feature_importance = feature_importance_analysis(initial_model, feature_names)
    
    # Cross-validation
    cv_scores = cross_validation(initial_model, X_train, y_train)
    
    # Hyperparameter tuning
    best_model, best_cv_score, best_params = hyperparameter_tuning(X_train, y_train)
    
    # Evaluate optimized model
    print("\n=== Optimized Model Evaluation ===")
    best_model.fit(X_train, y_train)
    y_pred_optimized = best_model.predict(X_test)
    optimized_accuracy = accuracy_score(y_test, y_pred_optimized)
    optimized_f1 = f1_score(y_test, y_pred_optimized, average='weighted')
    
    print(f"Original Model - Accuracy: {accuracy:.4f}, F1-Score: {f1:.4f}")
    print(f"Optimized Model - Accuracy: {optimized_accuracy:.4f}, F1-Score: {optimized_f1:.4f}")
    print(f"Improvement - Accuracy: {optimized_accuracy - accuracy:+.4f}, F1-Score: {optimized_f1 - f1:+.4f}")
    
    # Demonstrate predictions with recommendations
    demonstrate_predictions(best_model, X_test, y_test, le, scaler)
    
    # Final performance summary
    print("\n=== FINAL MODEL PERFORMANCE SUMMARY ===")
    print(f"Dataset: Breast Cancer Dataset")
    print(f"Model: Random Forest Classifier")
    print(f"Total Samples: {len(df)}")
    print(f"Training Samples: {len(X_train)}")
    print(f"Test Samples: {len(X_test)}")
    print(f"Features: {X_train.shape[1]}")
    print(f"Classes: {len(le.classes_)} ({', '.join(le.classes_)})")
    print(f"\nPerformance Metrics:")
    print(f"  Accuracy: {optimized_accuracy:.4f}")
    print(f"  F1-Score (Weighted): {optimized_f1:.4f}")
    print(f"  Precision (Weighted): {precision_score(y_test, y_pred_optimized, average='weighted'):.4f}")
    print(f"  Recall (Weighted): {recall_score(y_test, y_pred_optimized, average='weighted'):.4f}")
    print(f"\nCross-Validation Score: {best_cv_score:.4f}")
    print(f"Best Parameters: {best_params}")
    
    # Save model and artifacts
    save_model_and_artifacts(best_model, scaler, le)
    
    print("\n=== Analysis Complete ===")

if __name__ == "__main__":
    main()
