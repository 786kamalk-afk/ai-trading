"""Volume-based indicators and divergence detection utilities.

Provides VWAP, OBV computations and simple divergence detector between price and OBV.
"""
from typing import Tuple
import pandas as pd
import numpy as np

def vwap(df: pd.DataFrame, price_col: str = 'close', volume_col: str = 'volume') -> pd.Series:
    """Compute VWAP over the provided DataFrame (expects 'price' and 'volume' columns).
    Returns a Series aligned with df index containing VWAP cumulative values.
    """
    if price_col not in df.columns or volume_col not in df.columns:
        raise ValueError('price or volume column missing')
    pv = df[price_col] * df[volume_col]
    cum_pv = pv.cumsum()
    cum_v = df[volume_col].cumsum()
    return cum_pv / cum_v.replace(0, pd.NA)

def obv(df: pd.DataFrame, price_col: str = 'close', volume_col: str = 'volume') -> pd.Series:
    """Compute On-Balance Volume (OBV)."""
    if price_col not in df.columns or volume_col not in df.columns:
        raise ValueError('price or volume column missing')
    direction = df[price_col].diff().fillna(0).apply(lambda x: 1 if x>0 else (-1 if x<0 else 0))
    return (direction * df[volume_col]).cumsum()

def detect_obv_divergence(df: pd.DataFrame, price_col: str = 'close', obv_col: str = None, lookback: int = 5) -> pd.Series:
    """Detect simple divergences: returns Series with values:
    1 -> bullish divergence (price lower low, OBV higher low)
    -1 -> bearish divergence (price higher high, OBV lower high)
    0 -> no divergence
    This is a heuristic, meant as a confirmation filter for signals.
    """
    data = df.copy()
    if obv_col is None:
        data['_obv'] = obv(data, price_col=price_col, volume_col='volume')
        obv_col = '_obv'
    else:
        data['_obv'] = data[obv_col]

    res = pd.Series(0, index=data.index)

    for i in range(lookback, len(data)):
        window = data.iloc[i-lookback:i+1]
        price = window[price_col]
        obv_s = window['_obv']
        # price makes higher high but obv makes lower high -> bearish divergence
        if price.iloc[-1] > price.max() and obv_s.iloc[-1] < obv_s.max():
            res.iloc[i] = -1
        # price makes lower low but obv makes higher low -> bullish divergence
        elif price.iloc[-1] < price.min() and obv_s.iloc[-1] > obv_s.min():
            res.iloc[i] = 1
    return res
