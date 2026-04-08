import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import plotly.express as px

def run_segmentation(df):
    """
    Input: DataFrame with customer transaction history
    Output: Plotly chart showing segments
    """
    # 1. Feature Engineering: RFM
    # Assume 'snapshot_date' is today
    snapshot_date = df['order_date'].max() + pd.Timedelta(days=1)
    
    rfm = df.groupby('customer_id').agg({
        'order_date': lambda x: (snapshot_date - x.max()).days,
        'order_id': 'count',
        'total_amount': 'sum'
    }).rename(columns={
        'order_date': 'Recency',
        'order_id': 'Frequency',
        'total_amount': 'Monetary'
    })

    # 2. Scaling
    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm)

    # 3. K-Means Clustering (using k=4 as a default)
    kmeans = KMeans(n_clusters=4, init='k-means++', random_state=42)
    rfm['Cluster'] = kmeans.fit_predict(rfm_scaled)

    # 4. Visualization
    fig = px.scatter_3d(
        rfm, x='Recency', y='Frequency', z='Monetary',
        color='Cluster', title="Customer Segments (RFM Analysis)",
        labels={'Cluster': 'Segment ID'}
    )
    
    return fig, rfm