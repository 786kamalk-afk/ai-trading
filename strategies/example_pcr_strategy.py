"""Example strategy that uses PCR z-score signals and OBV divergence as filter."""
import pandas as pd
from indicators.pcr_advanced import rolling_pcr, pcr_signal
from indicators.volume_divergence import detect_obv_divergence

def generate_signals(option_chain: pd.DataFrame, price_df: pd.DataFrame):
    # compute PCR rolling and z-score
    pcr_df = rolling_pcr(option_chain, group_by='date', window=5)
    pcr_signals = pcr_signal(pcr_df, z_threshold=1.0)
    # align signals to price dates (simple join)
    sig = pd.DataFrame(0, index=price_df.index, columns=['entry','exit'])
    # naive mapping: if pcr signal on a date is bullish -> entry next day
    for dt, val in pcr_signals.items():
        try:
            # find next price index >= date
            price_idx = price_df.index.searchsorted(pd.to_datetime(dt))
            if price_idx < len(price_df):
                if val == 1:
                    sig.iloc[price_idx, 0] = 1
                elif val == -1:
                    sig.iloc[price_idx, 0] = -1
        except Exception:
            continue
    # OBV filter: require no bearish divergence to enter long
    obv_div = detect_obv_divergence(price_df, lookback=5)
    # if obv_div at index == -1 then avoid entries
    for i in range(len(sig)):
        if sig.iloc[i,0] == 1 and obv_div.iloc[i] == -1:
            sig.iloc[i,0] = 0
    # simple exit after N days (e.g., 3)
    for i in range(len(sig)):
        if sig.iloc[i,0] != 0:
            exit_idx = min(len(sig)-1, i+3)
            sig.iloc[exit_idx,1] = 1
    return sig
