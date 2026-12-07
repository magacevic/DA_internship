import numpy as np
import pandas as pd
from pathlib import Path

from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from load_data import orders

project_dir = Path(__file__).resolve().parent.parent
output_dir = project_dir / 'outputs'

def prepare_data():
    # Only a couple of values were missing in delivery_fee_eur.
    # They were removed.

    cleaned_orders = orders.copy()
    cleaned_orders = cleaned_orders[
        cleaned_orders['delivery_fee_eur'].notna()
    ]

    print("Dataset shape:", cleaned_orders.shape)
    print("\nMissing values:")
    print(cleaned_orders.isna().sum())

    # Keep only records with available customer ratings.
    orders_nothing_missing = cleaned_orders[
        cleaned_orders['customer_rating'].notna()
    ]

    print("\nMissing values in complete dataset:")
    print(orders_nothing_missing.isna().sum())

    print("\nComplete dataset shape:")
    print(orders_nothing_missing.shape)

    return cleaned_orders, orders_nothing_missing

def analyze_correlations(data, features):
    correlation = data[features + ['customer_rating']].corr()

    print("\nCorrelation matrix:")
    print(correlation)

    correlation.to_csv(
        output_dir / "correlation_matrix.csv",
        index=True
    )

    return correlation

def evaluate_model(model_name, y_test, y_pred):
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)

    return {
        'Model': model_name,
        'MAE': mae,
        'RMSE': rmse,
        'R2': r2
    }

def train_and_evaluate_models(data, features):
    X = data[features]
    y = data['customer_rating']

    # Split data into training and testing sets.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        train_size=0.8,
        stratify=y,
        random_state=42
    )

    # Standardize data for regression models.
    scaler = StandardScaler()

    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    results = []

    # Linear Regression - not standardized
    model1 = LinearRegression()
    model1.fit(X_train, y_train)

    y_pred1 = model1.predict(X_test)

    results.append(
        evaluate_model(
            'Linear Regression, not standardized',
            y_test,
            y_pred1
        )
    )

    # Linear Regression - standardized
    model2 = LinearRegression()
    model2.fit(X_train_scaled, y_train)

    y_pred2 = model2.predict(X_test_scaled)

    results.append(
        evaluate_model(
            'Linear Regression, standardized',
            y_test,
            y_pred2
        )
    )

    # Ridge Regression
    model3 = Ridge()

    # Optimize alpha hyperparameter using GridSearchCV.
    param_grid = {
        'alpha': [0.01, 0.1, 1, 10, 100]
    }

    model_possibilities = GridSearchCV(
        estimator=model3,
        param_grid=param_grid,
        cv=5,
        scoring='neg_mean_squared_error'
    )

    model_possibilities.fit(X_train_scaled, y_train)

    best_model = model_possibilities.best_estimator_
    best_params = model_possibilities.best_params_

    print("\nBest Ridge parameters:", best_params)

    y_pred3 = best_model.predict(X_test_scaled)

    results.append(
        evaluate_model(
            'Ridge - optimized hyperparams',
            y_test,
            y_pred3
        )
    )

    results_df = pd.DataFrame(results)

    print("\nModel comparison:")
    print(results_df)

    results_df.to_csv(
        output_dir / "DataFrameLinearRegression.csv",
        index=False
    )

    return model1

def predict_missing_ratings(cleaned_orders, complete_orders, features):
    orders_missing_ratings = cleaned_orders[
        cleaned_orders['customer_rating'].isna()
    ].copy()

    print("\nOrders with missing ratings:")
    print(orders_missing_ratings.isna().sum())

    print("\nMissing ratings dataset shape:")
    print(orders_missing_ratings.shape)

    X = complete_orders[features]
    y = complete_orders['customer_rating']

    X_missing_ratings = orders_missing_ratings[features]

    # Train Linear Regression using all available customer ratings.
    model = LinearRegression()
    model.fit(X, y)

    predicted_ratings = model.predict(X_missing_ratings)

    # Keep predicted ratings within the valid range of 1 to 5.
    predicted_ratings = np.clip(predicted_ratings, 1, 5)

    cleaned_orders.loc[
        orders_missing_ratings.index,
        'customer_rating'
    ] = predicted_ratings

    print("\nMissing values after prediction:")
    print(cleaned_orders.isna().sum())

    cleaned_orders.to_csv(
        output_dir / "LR_orders.csv",
        index=False
    )

    print("\nPredicted ratings saved successfully.")

def main():
    print("Starting Linear Regression analysis...\n")

    features = [
        'order_amount_eur',
        'delivery_fee_eur',
        'discount_eur',
        'delivery_time_minutes'
    ]

    # Data preparation
    cleaned_orders, complete_orders = prepare_data()

    # Correlation analysis
    analyze_correlations(complete_orders, features)

    # Model training and comparison
    train_and_evaluate_models(complete_orders, features)

    # Prediction of missing customer ratings
    predict_missing_ratings(
        cleaned_orders,
        complete_orders,
        features
    )

    print("\nLinear Regression analysis completed successfully.")


if __name__ == "__main__":
    main()
