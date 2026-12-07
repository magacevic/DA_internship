
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

from load_data import (
    cities,
    people,
    restaurants,
    orders,
    dishes,
    order_items,
    city_market_metrics,
    cuisine_categories
)

project_dir = Path(__file__).resolve().parent.parent
output_dir = project_dir / 'outputs'


def save_plot(filename):
    plt.tight_layout()
    plt.savefig(output_dir / filename, dpi=300, bbox_inches='tight')
    plt.show()
    plt.close()


def analyze_spicy_dishes():

    # Value counts for spicy meals.
    # How many spicy meals are there in the dataset?

    dishes['is_spicy'].value_counts().plot(kind="bar")

    plt.title("Distribution of spicy dishes")
    plt.xlabel("Is spicy")
    plt.ylabel("Number of dishes")

    save_plot('spicy_meals.png')


def analyze_dish_prices():
    """Analyze dish prices using a boxplot."""

    # Boxplot to analyse dish prices.
    # Finding outliers in dish prices helped later.

    plt.figure(figsize=(6, 4))

    sns.boxplot(data=dishes, x='price_eur')

    plt.title('Distribution of dish prices')
    plt.xlabel('Dish Price in EUR')

    save_plot('dish_prices_box_plot.png')


def analyze_order_amounts():
    """Analyze order amounts using a boxplot."""

    # Boxplot for order amounts in EUR.
    # Outliers in order amounts helped later.

    plt.figure(figsize=(6, 4))

    sns.boxplot(data=orders, x='order_amount_eur')

    plt.title('Distribution of order amounts in EUR')
    plt.xlabel('Price in EUR')

    save_plot('order_amounts_box_plot.png')


def analyze_order_item_prices():
    """Visualize the distribution of order item prices."""

    plt.figure(figsize=(8, 6))

    plt.hist(order_items['price_per_item_eur'], bins=25)

    plt.title("Histogram regarding order item prices")
    plt.xlabel('Price in EUR')
    plt.ylabel('Frequency')

    save_plot('order_item_prices_histogram.png')


#IQR Function to detect outliers
def IQR(data, features):
    """Detect outliers using the Interquartile Range (IQR) method."""

    iqr_results = {
        'min': [],
        'lower': [],
        'num_below_lower': [],
        'max': [],
        'upper': [],
        'num_above_upper': []
    }

    for name in features:

        Q1, Q3 = data[name].quantile([0.25, 0.75])
        iqr = Q3 - Q1

        upper = Q3 + (1.5 * iqr)
        lower = Q1 - (1.5 * iqr)

        num_below_lower = (data[name] < lower).sum()
        num_above_upper = (data[name] > upper).sum()

        iqr_results['min'].append(data[name].min())
        iqr_results['lower'].append(lower)
        iqr_results['num_below_lower'].append(num_below_lower)

        iqr_results['max'].append(data[name].max())
        iqr_results['upper'].append(upper)
        iqr_results['num_above_upper'].append(num_above_upper)

    return pd.DataFrame(iqr_results, index=features)


def analyze_outliers():
    """Detect and display outliers in selected datasets."""

    # Orders: order amount and delivery time
    outliers_order_prices = IQR(
        orders,
        ['order_amount_eur', 'delivery_time_minutes']
    )

    print("\nOutliers in orders:")
    print(outliers_order_prices)

    # Dishes: price and popularity
    outliers_dish_prices = IQR(
        dishes,
        ['price_eur', 'popularity_score']
    )

    print("\nOutliers in dishes:")
    print(outliers_dish_prices)

    # Restaurants: total orders and number of dishes
    outliers_restaurants = IQR(
        restaurants,
        ['total_orders_count', 'number_of_dishes']
    )

    print("\nOutliers in restaurants:")
    print(outliers_restaurants)

def analyze_numeric_orders():

    orders_numeric = orders.select_dtypes(include='number')

    print("\nDescriptive statistics for orders:")
    print(orders_numeric.describe())


def main():
    # Data visualization
    analyze_spicy_dishes()
    analyze_dish_prices()
    analyze_order_amounts()
    analyze_order_item_prices()

    # Outlier detection
    analyze_outliers()

    # Descriptive statistics
    analyze_numeric_orders()

    print("\nData analysis completed successfully.")


if __name__ == "__main__":
    main()
