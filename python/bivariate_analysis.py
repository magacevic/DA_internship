import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

from load_data import (
    cities,
    restaurants,
    orders,
    dishes,
    city_market_metrics
)

project_dir = Path(__file__).resolve().parent.parent
output_dir = project_dir / 'outputs'

def save_plot(filename):
    plt.tight_layout()
    plt.savefig(output_dir / filename, dpi=300, bbox_inches='tight')
    plt.show()
    plt.close()


def plot_correlation_matrix(data, title, filename, cmap="seismic"):
    correlation_matrix = data.corr()

    plt.figure(figsize=(6, 4))

    sns.heatmap(
        correlation_matrix,
        annot=True,
        cmap=cmap,
        vmax=1,
        vmin=-1
    )

    plt.title(title)

    save_plot(filename)


def plot_scatterplot(data, x, y, title, xlabel, ylabel, filename):
    plt.figure(figsize=(9, 6))

    sns.scatterplot(data=data, x=x, y=y)

    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)

    save_plot(filename)


def analyze_restaurants():
    # Cuisine category id is not important but it is kept.
    # Very low correlation due to AI-generated data.

    restaurant_analysis = restaurants[
        [
            'cuisine_category_id',
            'total_orders_count',
            'number_of_dishes',
            'average_rating'
        ]
    ]

    plot_correlation_matrix(
        restaurant_analysis,
        "Restaurant features correlation matrix",
        "restaurant_features_correlation_matrix.png"
    )


def analyze_city_market_metrics():

    # Slightly higher correlation between average order value
    # and inflation rate.

    city_mm_analysis = city_market_metrics[
        [
            'avg_order_value_eur',
            'total_orders_count',
            'inflation_rate_percent',
            'avg_delivery_time_minutes',
            'delivery_cost_per_km_eur'
        ]
    ]

    plot_correlation_matrix(
        city_mm_analysis,
        "City market metrics features correlation matrix",
        "city_market_metrics_correlation_matrix.png",
        cmap="coolwarm"
    )


def analyze_orders():
    # Delivery fee and order amount are correlated,
    # but there is no exact pattern, as delivery fee
    # is not always proportional to order amount.

    orders_analysis = orders[
        [
            'order_amount_eur',
            'delivery_fee_eur',
            'discount_eur',
            'delivery_time_minutes',
            'customer_rating'
        ]
    ]

    plot_correlation_matrix(
        orders_analysis,
        "Order features correlation matrix",
        "order_features_correlation_matrix.png",
        cmap="PiYG"
    )


def analyze_dishes():

    # Cuisine category id is not important.
    # Low correlation among data.

    dishes_analysis = dishes[
        [
            'cuisine_category_id',
            'popularity_score',
            'price_eur'
        ]
    ]

    plot_correlation_matrix(
        dishes_analysis,
        "Dish features correlation matrix",
        "dish_features_correlation_matrix.png"
    )


def analyze_cities_and_market_metrics():

    # Merge Cities with City Market Metrics to showcase
    # further correlations within attributes.
    # Correlation between population and unemployment rate is negative,
    # which is expected, as bigger cities have more job opportunities.

    merged_df = pd.merge(
        cities,
        city_market_metrics,
        on='city_id',
        how='left'
    )

    useful_features = merged_df[
        [
            'population',
            'avg_order_value_eur',
            'inflation_rate_percent',
            'unemployment_rate_percent'
        ]
    ]

    plot_correlation_matrix(
        useful_features,
        "Merged cities and city market metrics correlation",
        "merged_cities_city_market_metrics_correlation_matrix.png"
    )

    return merged_df


def analyze_population_and_unemployment(merged_df):

    # Not very helpful, but it is expected that bigger cities
    # have lower unemployment rates.

    plot_scatterplot(
        merged_df,
        x='population',
        y='unemployment_rate_percent',
        title='Population vs Unemployment Rate',
        xlabel='Population',
        ylabel='Unemployment Rate (%)',
        filename='population_vs_unemployment_rate_scatterplot.png'
    )


def analyze_dish_prices_and_popularity():

    # Data points are scattered without a clear pattern.

    plot_scatterplot(
        dishes,
        x='price_eur',
        y='popularity_score',
        title='Popularity and prices',
        xlabel='Price (EUR)',
        ylabel='Popularity Score',
        filename='dish_prices_vs_popularity_scatterplot.png'
    )

def analyze_customer_orders_and_delivery():

    customer_analysis = orders.groupby('customer_id').agg(
        total_orders=('order_id', 'nunique'),
        avg_delivery_time=('delivery_time_minutes', 'mean')
    ).reset_index()

    customer_analysis = customer_analysis.dropna(
        subset=['total_orders', 'avg_delivery_time']
    )

    print("\nCustomer analysis:")
    print(customer_analysis.head())

    correlation = customer_analysis['total_orders'].corr(
        customer_analysis['avg_delivery_time'],
        method='pearson'
    )

    print(f"Number of customers: {len(customer_analysis)}")
    print(f"Pearson correlation: {correlation:.4f}")

def main():
    # Correlation matrices
    analyze_restaurants()
    analyze_city_market_metrics()
    analyze_orders()
    analyze_dishes()

    # Cities and market metrics
    merged_df = analyze_cities_and_market_metrics()

    # Scatterplots
    analyze_population_and_unemployment(merged_df)
    analyze_dish_prices_and_popularity()

    # Customer analysis
    analyze_customer_orders_and_delivery()

    print("\nCorrelation analysis completed successfully.")


if __name__ == "__main__":
    main()
