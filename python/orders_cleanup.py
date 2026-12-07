import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from load_data import orders
from pathlib import Path
#As the data is not very correlated the linear regression method did not give good results, so it was decided to clean the data and remove null values in order to get better results

project_dir = Path(__file__).resolve().parent.parent
output_dir = project_dir / 'outputs'

def missing_values_analysis(data):
    "Analyzing missing values in the orders table"
    print("Missing values analysis for orders table")
    print(data.isna().sum())
    print("----------------------")

def remove_missing_delivery_values(data):
    return data[data['delivery_fee_eur'].notna()].copy()

def fill_missing_customer_rating(data):
    "Filling missing values in customer_rating column using median of groups based on discount, order amount and delivery time"
    group_median = data.groupby(
        ['discount_eur', 'order_amount_eur', 'delivery_time_minutes']
    )['customer_rating'].transform('median')

    data['customer_rating'] = data['customer_rating'].fillna(group_median)

    #If there are still missing values, fill them with the overall median
    data['customer_rating'] = data['customer_rating'].fillna(
        data['customer_rating'].median()
    )

    return data

def save_cleaned_data(data):
    """Save the cleaned orders dataset."""

    data.to_csv(output_dir / 'orders_cleaned.csv', index=False)


def main():
    """Execute the orders data cleaning workflow."""

    print("Initial dataset:")
    print(orders.head())
    missing_values_analysis(orders)

    cleaned_orders = remove_missing_delivery_values(orders)

    cleaned_orders = fill_missing_customer_rating(cleaned_orders)

    print("Missing values after cleaning:")
    missing_values_analysis(cleaned_orders)

    save_cleaned_data(cleaned_orders)

    print("Orders data cleaning completed successfully!")


if __name__ == '__main__':
    main()