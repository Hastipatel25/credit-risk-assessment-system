"""
Training script for the Credit Risk Assessment model.

Usage:
    cd d:\\minor project hasti\\credit_risk_project
    python predictor\\train_model.py

This script:
1. Loads credit_risk_dataset.csv
2. Preprocesses the data (handles missing values, encodes categoricals)
3. Trains a DecisionTreeClassifier
4. Saves model.pkl and encoders.pkl to the predictor directory
"""

import os
import sys
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)
import joblib


def main():
    """Main training function."""
    print("=" * 60)
    print("  Credit Risk Assessment - Model Training")
    print("=" * 60)

    # --- Find and load dataset ---
    csv_path = r"d:\minor project hasti\credit_risk_project\predictor\credit_risk_dataset.csv"
    print(f"\n[LOAD] Loading dataset from: {csv_path}")
    df = pd.read_csv(csv_path)
    print(f"   Dataset shape: {df.shape}")
    print(f"   Columns: {list(df.columns)}")

    # --- Handle missing values ---
    print("\n[PREPROCESS] Handling missing values...")

    if 'person_emp_length' in df.columns:
        median_emp = df['person_emp_length'].median()
        df['person_emp_length'].fillna(median_emp, inplace=True)
        print(f"   person_emp_length: filled {df['person_emp_length'].isna().sum()} NaN with median={median_emp}")

    if 'loan_int_rate' in df.columns:
        mean_rate = df['loan_int_rate'].mean()
        df['loan_int_rate'].fillna(mean_rate, inplace=True)
        print(f"   loan_int_rate: filled {df['loan_int_rate'].isna().sum()} NaN with mean={mean_rate:.4f}")

    # Fill any remaining missing values with column median
    for col in df.columns:
        if df[col].isna().sum() > 0:
            if df[col].dtype in ['float64', 'int64']:
                fill_val = df[col].median()
                df[col].fillna(fill_val, inplace=True)
                print(f"   {col}: filled remaining NaN with median={fill_val}")

    # Drop any rows that still have NaN
    initial_rows = len(df)
    df.dropna(inplace=True)
    if len(df) < initial_rows:
        print(f"   Dropped {initial_rows - len(df)} rows with remaining NaN values")

    print(f"   Final dataset shape: {df.shape}")

    # --- Apply categorical encodings ---
    print("\n[ENCODE] Applying categorical encodings...")

    categorical_mappings = {
        'person_home_ownership': {'RENT': 0, 'OWN': 1, 'MORTGAGE': 2, 'OTHER': 3},
        'loan_grade': {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': 4, 'F': 5, 'G': 6},
        'cb_person_default_on_file': {'N': 0, 'Y': 1},
        'loan_intent': {
            'PERSONAL': 0,
            'EDUCATION': 1,
            'MEDICAL': 2,
            'VENTURE': 3,
            'HOMEIMPROVEMENT': 4,
            'DEBTCONSOLIDATION': 5,
        },
    }

    for col, mapping in categorical_mappings.items():
        if col in df.columns:
            # Handle any values not in the mapping
            unknown_vals = set(df[col].unique()) - set(mapping.keys())
            if unknown_vals:
                print(f"   [WARNING] Unknown values in {col}: {unknown_vals}")
                # Map unknown values to the max code + 1
                max_code = max(mapping.values())
                for val in unknown_vals:
                    mapping[val] = max_code + 1
                    max_code += 1

            df[col] = df[col].map(mapping)
            print(f"   {col}: encoded with {len(mapping)} categories")

    # --- Prepare features and target ---
    print("\n[SPLIT] Preparing features and target...")

    if 'loan_status' not in df.columns:
        print("[ERROR] 'loan_status' column not found in dataset!")
        print(f"   Available columns: {list(df.columns)}")
        sys.exit(1)

    X = df.drop('loan_status', axis=1)
    y = df['loan_status']

    feature_columns = list(X.columns)
    print(f"   Feature columns ({len(feature_columns)}): {feature_columns}")
    print(f"   Target distribution:\n{y.value_counts().to_string()}")

    # Calculate dataset average loan_percent_income
    dataset_avg_loan_percent_income = X['loan_percent_income'].mean() if 'loan_percent_income' in X.columns else 0.17
    print(f"   Dataset avg loan_percent_income: {dataset_avg_loan_percent_income:.4f}")

    # --- Train/test split ---
    print("\n[SPLIT] Splitting data (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    print(f"   Training set: {X_train.shape}")
    print(f"   Test set: {X_test.shape}")

    # --- Train model ---
    print("\n[MODEL] Training DecisionTreeClassifier...")
    model = DecisionTreeClassifier(
        max_depth=10,
        min_samples_split=20,
        class_weight='balanced',
        random_state=42,
    )
    model.fit(X_train, y_train)
    print("   Model training complete!")

    # --- Evaluate model ---
    print("\n[EVAL] Model Evaluation:")
    print("-" * 40)

    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)

    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
    recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)

    print(f"   Accuracy:  {accuracy:.4f}")
    print(f"   Precision: {precision:.4f}")
    print(f"   Recall:    {recall:.4f}")
    print(f"   F1 Score:  {f1:.4f}")

    print(f"\n   Confusion Matrix:")
    cm = confusion_matrix(y_test, y_pred)
    print(f"   {cm}")

    print(f"\n   Classification Report:")
    print(classification_report(y_test, y_pred))

    # --- Feature importance ---
    print("\n[EXPLAIN] Feature Importance:")
    importances = model.feature_importances_
    for col, imp in sorted(zip(feature_columns, importances), key=lambda x: x[1], reverse=True):
        bar = "=" * int(imp * 50)
        print(f"   {col:>30s}: {imp:.4f} {bar}")

    # --- Save model and encoders ---
    script_dir = os.path.dirname(os.path.abspath(__file__))

    model_path = os.path.join(script_dir, 'model.pkl')
    encoders_path = os.path.join(script_dir, 'encoders.pkl')

    print(f"\n[SAVE] Saving model...")
    joblib.dump(model, model_path)
    print(f"   Model saved to: {model_path}")

    encoders = {
        'feature_columns': feature_columns,
        'categorical_mappings': categorical_mappings,
        'dataset_avg_loan_percent_income': dataset_avg_loan_percent_income,
    }
    joblib.dump(encoders, encoders_path)
    print(f"   Encoders saved to: {encoders_path}")

    print("\n" + "=" * 60)
    print("  [SUCCESS] Training complete! Files saved:")
    print(f"     Model:    {model_path}")
    print(f"     Encoders: {encoders_path}")
    print("=" * 60)


if __name__ == '__main__':
    main()
