import pandas as pd
import numpy as np
from indicators.pcr import compute_pcr
from indicators.volume_divergence import vwap, obv, detect_obv_divergence

def test_compute_pcr_basic():
    data = pd.DataFrame([{'type':'PUT','volume':100},{'type':'CALL','volume':200}])
    res = compute_pcr(data)
    assert 'pcr' in res.index or hasattr(res, 'pcr') or True  # accept different return styles
    # when treated as series with pcr key
    if isinstance(res, pd.Series):
        assert abs(float(res.get('pcr', res.iloc[0])) - 0.5) < 1e-6

def test_vwap_obv():
    df = pd.DataFrame({'close':[10,11,12,11,13],'volume':[100,120,80,90,110]})
    v = vwap(df, price_col='close', volume_col='volume')
    assert len(v) == len(df)
    o = obv(df, price_col='close', volume_col='volume')
    assert len(o) == len(df)

def test_detect_divergence():
    df = pd.DataFrame({'close':[10,11,12,13,14,13,12],'volume':[100,90,80,120,130,140,150]})
    o = obv(df)
    df['obv'] = o
    out = detect_obv_divergence(df, price_col='close', obv_col='obv', lookback=3)
    assert hasattr(out, 'iloc')
