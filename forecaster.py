import pandas as pd
from prophet import Prophet
import plotly.graph_objs as go

def run_forecast(df):
    """
    Input: DataFrame with 'order_date' and 'total_amount'
    Output: A Plotly figure
    """
    # 1. Prepare data for Prophet
    df_prophet = df.rename(columns={'order_date': 'ds', 'total_amount': 'y'})
    df_prophet['ds'] = pd.to_datetime(df_prophet['ds']).dt.tz_localize(None) # Remove timezone for Prophet
    
    # 2. Group by day (Prophet works best with daily aggregates)
    df_daily = df_prophet.groupby('ds').sum().reset_index()

    # 3. Initialize and Fit
    model = Prophet(yearly_seasonality=True, daily_seasonality=False)
    model.fit(df_daily)

    # 4. Create Future Dates (Next 30 days)
    future = model.make_future_dataframe(periods=30)
    forecast = model.predict(future)

    # 5. Build Plotly Chart
    fig = go.Figure()
    # Actuals
    fig.add_trace(go.Scatter(x=df_daily['ds'], y=df_daily['y'], name="Actual Sales", mode='markers'))
    # Forecast
    fig.add_trace(go.Scatter(x=forecast['ds'], y=forecast['yhat'], name="Forecast", line=dict(color='blue')))
    # Uncertainty (Upper/Lower)
    fig.add_trace(go.Scatter(x=forecast['ds'], y=forecast['yhat_upper'], fill=None, mode='lines', line_color='rgba(0,0,255,0)', showlegend=False))
    fig.add_trace(go.Scatter(x=forecast['ds'], y=forecast['yhat_lower'], fill='tonexty', mode='lines', line_color='rgba(0,0,255,0)', name="Uncertainty"))

    return fig