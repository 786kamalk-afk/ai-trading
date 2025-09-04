

## Paper trading quickstart

1. Create a Python virtualenv and install requirements: `python -m venv venv && venv\Scripts\activate && pip install -r requirements.txt`
2. Prepare historical data as CSV (example path: `data/sample_prices.csv`). Schema: datetime,indexed; open,high,low,close,volume columns.
3. Write a signals generator (or use existing strategies) that outputs a DataFrame aligned with data index with 'entry' and 'exit' columns.
4. Run `python -c "from backtest.engine import run_backtest; import pandas as pd; df=pd.read_csv('data/sample_prices.csv', index_col=0, parse_dates=True); signals=...; out=run_backtest(df, signals); print(out['equity'].tail())"`
5. For live paper-trading, adapt signals generator to your broker/paper API and replace backtest runner with an execution wrapper that sends paper orders.


## Pro features implemented now

- Advanced PCR computation and signal generation (indicators/pcr_advanced.py)
- Option chain CSV loader and NSEFetcher placeholder (data/option_chain.py)
- Enhanced backtester with slippage, commission, next-bar fills (backtest/engine_enhanced.py)
- Risk manager module (risk/manager.py) for sizing and drawdown checks
- Strategies example using PCR + OBV filter (strategies/example_pcr_strategy.py)
- Unit tests for advanced modules and CI updated to run lint + coverage
