"""Simple vectorized backtester.

Expects a DataFrame `df` with index = datetime and columns:
- 'open','high','low','close','volume'
A signals DataFrame should contain columns:
- 'entry' (1 for long entry, -1 for short entry, 0 no entry)
- 'exit'  (1 to exit current position)
This backtester is deterministic and intended for paper-trade simulation and unit testing.
"""
import pandas as pd
import numpy as np

def run_backtest(df: pd.DataFrame, signals: pd.DataFrame, initial_capital: float = 100000.0, 
                 position_size: float = 0.1, slippage: float = 0.0005, commission: float = 0.0003):
    """Run a vectorized backtest.
    position_size is fraction of capital to allocate per trade (e.g., 0.1 = 10%)
    Returns a dict with equity curve and trades DataFrame.
    """
    # align
    data = df.copy().sort_index()
    sig = signals.reindex(data.index).fillna(0)

    capital = initial_capital
    equity = []
    position = 0.0  # positive for long, negative for short
    entry_price = None
    trades = []

    for i, idx in enumerate(data.index):
        price = data.loc[idx, 'open'] if 'open' in data.columns else data.loc[idx, 'close']
        # exit signal processed first
        if sig.loc[idx].get('exit', 0):
            if position != 0:
                # close at price with slippage and commission
                pnl = (price - entry_price) * (position / entry_price) * capital if entry_price else 0
                # simpler: treat position as fraction so compute realized return
                realized = position * capital * ((price - entry_price) / entry_price) if entry_price else 0
                commission_cost = abs(position) * capital * commission
                capital += realized - commission_cost
                trades.append({'index': idx, 'action': 'exit', 'price': price, 'position': position, 'capital': capital})
                position = 0.0
                entry_price = None
        # entry
        if sig.loc[idx].get('entry', 0) != 0 and position == 0:
            side = sig.loc[idx]['entry']
            allocation = capital * position_size
            qty = allocation / price if price != 0 else 0
            entry_price = price * (1 + slippage * (1 if side>0 else -1))
            position = side * (allocation / entry_price)
            trades.append({'index': idx, 'action': 'entry', 'price': entry_price, 'position': position, 'capital': capital})
        # record equity mark-to-market
        mtm = capital + (position * data.loc[idx, 'close'] * (capital / (initial_capital))) if position != 0 else capital
        equity.append({'index': idx, 'equity': mtm})

    equity_df = pd.DataFrame(equity).set_index('index')
    trades_df = pd.DataFrame(trades)
    return {'equity': equity_df, 'trades': trades_df}
