"""PCR (Put/Call Ratio) indicator utilities.

Functions expect a pandas.DataFrame option_chain with columns:
- 'type' : 'PUT' or 'CALL' (case-insensitive)
- 'volume' or 'trade_volume' : numeric
- 'open_interest' optional
- 'date' optional (for aggregations)

This is a simple, well-documented implementation suitable for unit testing.
"""
from typing import Optional
import pandas as pd
import numpy as np

def compute_pcr(option_chain: pd.DataFrame, by: Optional[str] = None, volume_col: str = 'volume') -> pd.Series:
    """Compute Put/Call Ratio (PCR).
    If `by` is provided (e.g., 'date' or 'expiry'), returns a Series indexed by that grouping key.
    Otherwise returns a single-value Series with index ['pcr'].
    """
    df = option_chain.copy()
    # normalize type column
    if 'type' in df.columns:
        df['type'] = df['type'].astype(str).str.upper()
    else:
        raise ValueError("option_chain must contain a 'type' column with values 'PUT'/'CALL'")

    if volume_col not in df.columns:
        raise ValueError(f"volume column '{volume_col}' not found in option_chain")

    def _agg(g):
        put = g.loc[g['type']=='PUT', volume_col].sum()
        call = g.loc[g['type']=='CALL', volume_col].sum()
        # avoid division by zero
        pcr = np.nan if (call == 0 and put == 0) else (put / (call if call != 0 else np.nan))
        return pd.Series({'put': put, 'call': call, 'pcr': pcr})

    if by and by in df.columns:
        res = df.groupby(by).apply(_agg)
        return res['pcr']
    else:
        s = _agg(df)
        return pd.Series({'pcr': s['pcr'], 'put': s['put'], 'call': s['call']})

if __name__ == '__main__':
    # quick smoke test
    import pandas as pd
    data = pd.DataFrame([{'type':'PUT','volume':100},{'type':'CALL','volume':200}])
    print(compute_pcr(data))
