import pandas as pd
from indicators.pcr_advanced import rolling_pcr, pcr_signal

def test_rolling_pcr_and_signal():
    data = pd.DataFrame([{'date':'2020-01-01','type':'PUT','volume':100},
                         {'date':'2020-01-01','type':'CALL','volume':200},
                         {'date':'2020-01-02','type':'PUT','volume':300},
                         {'date':'2020-01-02','type':'CALL','volume':100}])
    data['date'] = pd.to_datetime(data['date'])
    rp = rolling_pcr(data, group_by='date', volume_col='volume', window=2)
    sig = pcr_signal(rp, z_threshold=0.1)
    assert 'pcr_z' in rp.columns
    assert hasattr(sig, 'iloc')
