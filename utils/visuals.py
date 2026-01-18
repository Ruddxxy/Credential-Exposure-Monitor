import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.risk_levels import get_risk_color


def plot_breach_timeline(breaches: list):
    """
    Generates a scatter plot of breaches over time.
    """
    if not breaches:
        return None

    data = []
    for b in breaches:
        # Parse date, default to 2000 if unknown
        date_str = b.get("BreachDate", "2000-01-01")
        name = b.get("Name", "Unknown")
        domain = b.get("Domain", "")
        data.append({"Date": date_str, "Name": name, "Domain": domain})

    df = pd.DataFrame(data)
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date")

    fig = px.scatter(
        df,
        x="Date",
        y="Name",
        title="Breach Timeline",
        labels={"Date": "Year of Breach", "Name": "Service"},
        template="plotly_dark"
    )
    fig.update_traces(marker=dict(size=12, color='red'))
    return fig


def plot_risk_gauge(risk_score: float):
    """
    Optional: If we want a fancy gauge instead of st.progress
    """
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=risk_score * 100,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': "Risk Score"},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': get_risk_color(risk_score)},
            'steps': [
                {'range': [0, 30], 'color': "lightgreen"},
                {'range': [30, 70], 'color': "lightyellow"},
                {'range': [70, 100], 'color': "salmon"}],
        }
    ))
    fig.update_layout(height=300)
    return fig
