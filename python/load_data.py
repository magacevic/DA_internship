from pathlib import Path
import pandas as pd

project_dir = Path(__file__).resolve().parent.parent

data_dir = project_dir / 'data' / 'raw'

cities = pd.read_csv(data_dir / 'cities.csv')
people = pd.read_csv(data_dir / 'people.csv')
restaurants = pd.read_csv(data_dir / 'restaurants.csv')
orders = pd.read_csv(data_dir / 'orders_with_nulls.csv')
dishes = pd.read_csv(data_dir / 'dishes.csv', encoding='cp1252')
order_items = pd.read_csv(data_dir / 'order_items.csv')  
city_market_metrics = pd.read_csv(data_dir / 'city_market_metrics_with_nulls.csv')
cuisine_categories = pd.read_csv(data_dir / 'cuisine_categories.csv')

print("All data files have been loaded successfully.")