import pandas as pd
from backtest.engine import run_backtest

def test_backtest_smoke():
    dates = pd.date_range('2020-01-01', periods=10, freq='D')
    df = pd.DataFrame({'open':[10+i for i in range(10)], 'close':[10+i for i in range(10)], 'volume':[100]*10}, index=dates)
    signals = pd.DataFrame(0, index=dates, columns=['entry','exit'])
    signals.loc[dates[1],'entry'] = 1
    signals.loc[dates[3],'exit'] = 1
    out = run_backtest(df, signals)
    assert 'equity' in out and 'trades' in out
