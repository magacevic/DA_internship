import pandas as pd
import numpy as np
import seaborn as sns
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
from sklearn.metrics import silhouette_samples, silhouette_score
from sklearn.preprocessing import StandardScaler
from pathlib import Path

#loading data
from load_data import (cities, restaurants)

#output dir
project_dir = Path(__file__).resolve().parent.parent
output_dir = project_dir / 'outputs'

def preparing_data(restaurants, cities):
    "Merging restaurants and cities tables to get population of each city, which is used as a feature for clustering"
    
    merged = pd.merge(restaurants, cities, on='city_id', how='inner')

    numeric_attributes = ['total_orders_count', 'average_rating', 'number_of_dishes', 'population']

    merged['population'] = np.log1p(merged['population']) #because of a large gap between smallest and biggest city

    X = merged[numeric_attributes]

    return merged, X, numeric_attributes

def evaluate_clustering(X_scaled):
    "Scaling the data and evaluating clustering using silhouette score"

    #Used silhouette score to evaluate the quality of clustering. The silhouette score ranges from -1 to 1, where a higher value indicates better-defined clusters.
    ks = range(2,11)
    inits = ['random', 'k-means++'] #2 different initialization methods for k-means clustering: 'random' and 'k-means++'
    results = []

    for k in ks:
        for init in inits:

            kmeans = KMeans(n_clusters=k, init=init, n_init=10, random_state=42)

            labels = kmeans.fit_predict(X_scaled)

            results.append({'k':k, 'init':init, 'inertia':kmeans.inertia_, 'silhouette': silhouette_score(X_scaled, labels)})

    results = pd.DataFrame(results)

    results = results.sort_values(by='silhouette', ascending=False)

    results.to_csv(output_dir / 'kmeans_clustering_evaluation.csv', index=False)

    return results

def perform_clustering(merged, X_scaled, numeric_attributes):
    "Performing K-means clustering with the best k and init method based on silhouette score"

    kmeans = KMeans(n_clusters=6, init='k-means++', n_init=10, random_state=42)
    merged['cluster'] = kmeans.fit_predict(X_scaled)

    merged[['restaurant_id', 'restaurant_name', 'city_name', 'total_orders_count', 'average_rating', 'number_of_dishes', 'population', 'cluster']].to_csv(output_dir / 'restaurant_clusters.csv', index=False)
    restaurant_clusters = merged.copy()

    return merged, kmeans


def save_centroids(kmeans, scaler, numeric_attributes):
    "Saving the centroids of the clusters to a CSV file"

    centroids = pd.DataFrame(scaler.inverse_transform(kmeans.cluster_centers_),columns=numeric_attributes) #inverting the scaling to get the original values of centroids

    centroids['cluster'] = range(6)
    centroids.to_csv(output_dir / 'restaurant_centroids.csv', index=False)

    return centroids

def visualize_clusters(merged, centroids):
    "Visualizing the clusters and centroids"

    plt.figure(figsize=(10, 7))

    for label in range(6):
        cluster = merged[merged['cluster'] == label]

        plt.scatter(cluster['average_rating'],cluster['total_orders_count'],label=f'Cluster {label}',alpha=0.7)

    plt.scatter(centroids['average_rating'],centroids['total_orders_count'],color='black',marker='X',s=150,label='Centroids')

    plt.title('K-means clustering of restaurants (k=6)')
    plt.xlabel('Average rating')
    plt.ylabel('Total orders count')
    plt.legend()
    plt.grid(alpha=0.7)
    plt.savefig(output_dir / 'restaurant_clusters_kmeans.png',dpi=300, bbox_inches='tight')
    plt.show()
    plt.close()

def main():
    merged, X, numeric_attributes = preparing_data(restaurants, cities)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    results = evaluate_clustering(X_scaled)
    print(results)

    merged, kmeans = perform_clustering(merged, X_scaled, numeric_attributes)

    centroids = save_centroids(kmeans, scaler, numeric_attributes)

    visualize_clusters(merged, centroids)
    print("Restaurant clustering completed successfully!")

if __name__ == '__main__':
    main()