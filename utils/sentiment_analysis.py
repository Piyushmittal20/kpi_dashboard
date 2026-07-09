"""
sentiment_analysis.py
Helper functions that wrap TextBlob for the KPI Dashboard.
"""

from textblob import TextBlob
import pandas as pd


def get_sentiment_score(text: str) -> float:
    """Returns polarity score between -1 (negative) and +1 (positive)."""
    if not isinstance(text, str) or not text.strip():
        return 0.0
    return TextBlob(text).sentiment.polarity


def get_sentiment_label(score: float) -> str:
    """Buckets a polarity score into Positive / Neutral / Negative."""
    if score > 0.1:
        return "Positive"
    elif score < -0.1:
        return "Negative"
    return "Neutral"


def add_sentiment_columns(df: pd.DataFrame, text_col: str) -> pd.DataFrame:
    """Adds 'sentiment_score' and 'sentiment_label' columns to a dataframe."""
    df = df.copy()
    df["sentiment_score"] = df[text_col].apply(get_sentiment_score)
    df["sentiment_label"] = df["sentiment_score"].apply(get_sentiment_label)
    return df
