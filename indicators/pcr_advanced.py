"""Advanced PCR indicator with rolling PCR, z-score and simple signal generation."""
from typing import Optional
import pandas as pd
import numpy as np
from indicators.pcr import compute_pcr

def rolling_pcr(option_chain: pd.DataFrame, group_by: str = 'date', volume_col: str = 'volume', window: int = 5):
    """Compute rolling PCR series grouped by `group_by` (e.g., date).
    Returns DataFrame with columns ['pcr'] indexed by group key.
    """
    pcr_series = compute_pcr(option_chain, by=group_by, volume_col=volume_col)
    if isinstance(pcr_series, pd.Series):
        df = pcr_series.to_frame('pcr')
    else:
        df = pd.DataFrame(pcr_series)
    df['pcr_roll_mean'] = df['pcr'].rolling(window=window, min_periods=1).mean()
    df['pcr_roll_std'] = df['pcr'].rolling(window=window, min_periods=1).std().fillna(0)
    df['pcr_z'] = (df['pcr'] - df['pcr_roll_mean']) / (df['pcr_roll_std'].replace(0, np.nan))
    return df

def pcr_signal(pcr_df: pd.DataFrame, z_threshold: float = 1.0):
    """Simple signal: +1 bullish when z < -z_threshold (PCR unusually low), -1 bearish when z > z_threshold."""
    sig = pd.Series(0, index=pcr_df.index)
    sig.loc[pcr_df['pcr_z'] > z_threshold] = -1
    sig.loc[pcr_df['pcr_z'] < -z_threshold] = 1
    return sig
