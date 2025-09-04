"""Option chain data loader and adapter.

Provides:
- CSV loader: reads option chain CSV with columns: 'date','expiry','strike','type','volume','open_interest'
- Placeholder NSEFetcher class that documents how to implement live fetch using provider APIs.
"""
from typing import Optional
import pandas as pd

class CSVOptionChainLoader:
    def __init__(self, path: str, date_col: str = 'date', parse_dates=True):
        self.path = path
        self.date_col = date_col
        self.parse_dates = parse_dates

    def load(self) -> pd.DataFrame:
        df = pd.read_csv(self.path, parse_dates=[self.date_col] if self.parse_dates else None)
        # normalize columns
        df.columns = [c.strip() for c in df.columns]
        # ensure type column exists
        if 'type' not in df.columns:
            raise ValueError("CSV must contain 'type' column with values 'PUT'/'CALL'")
        return df

class NSEFetcher:
    """Placeholder class for fetching option chain from NSE or other exchange.
    Implement `fetch` using exchange API, authenticated client, or scraping (respecting terms).
    Example return: DataFrame with columns ['date','expiry','strike','type','volume','open_interest'].
    """
    def __init__(self, symbol: str):
        self.symbol = symbol

    def fetch(self):
        raise NotImplementedError("Implement exchange-specific option chain retrieval here")

