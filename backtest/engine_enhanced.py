"""Enhanced backtester with next-bar fills, slippage model, commissions, and performance metrics."""
import pandas as pd
import numpy as np

def run_backtest_enhanced(df: pd.DataFrame, signals: pd.DataFrame, initial_capital: float = 100000.0,
                          position_size_frac: float = 0.1, slippage_frac: float = 0.0005, commission_frac: float = 0.0003):
    """Run backtest using next bar open fills for entries/exits.
    Returns dict with equity, trades, and metrics.
    """
    data = df.copy().sort_index()
    sig = signals.reindex(data.index).fillna(0)

    capital = initial_capital
    position = 0.0
    entry_price = None
    trades = []

    for i in range(len(data)):
        idx = data.index[i]
        open_price = data.iloc[i]['open'] if 'open' in data.columns else data.iloc[i]['close']
        close_price = data.iloc[i]['close']

        # Process exits signaled at this index (we assume exit uses this bar's open)
        if sig.loc[idx].get('exit', 0) and position != 0:
            exit_price = open_price * (1 + slippage_frac * (1 if position>0 else -1))
            pnl = (exit_price - entry_price) * position * (capital / (initial_capital)) if entry_price else 0
            commission = abs(position) * capital * commission_frac
            capital += pnl - commission
            trades.append({'index': idx, 'action': 'exit', 'price': exit_price, 'position': position, 'capital': capital})
            position = 0.0
            entry_price = None

        # Process entries
        if sig.loc[idx].get('entry', 0) != 0 and position == 0:
            side = sig.loc[idx]['entry']
            allocation = capital * position_size_frac
            qty = allocation / open_price if open_price != 0 else 0
            entry_price = open_price * (1 + slippage_frac * (1 if side>0 else -1))
            position = side * qty
            commission = abs(position) * capital * commission_frac
            capital -= commission  # pay commission on entry
            trades.append({'index': idx, 'action': 'entry', 'price': entry_price, 'position': position, 'capital': capital})

    # compute equity series (mark-to-market using close prices)
    equity = []
    for i in range(len(data)):
        idx = data.index[i]
        close_price = data.iloc[i]['close']
        mtm = capital + (position * close_price * (capital / initial_capital)) if position != 0 else capital
        equity.append({'index': idx, 'equity': mtm})
    equity_df = pd.DataFrame(equity).set_index('index')

    # metrics
    returns = equity_df['equity'].pct_change().fillna(0)
    total_return = equity_df['equity'].iloc[-1] / equity_df['equity'].iloc[0] - 1 if len(equity_df)>0 else 0
    sharpe = returns.mean() / returns.std() * np.sqrt(252) if returns.std() != 0 else np.nan
    drawdown = (equity_df['equity'].cummax() - equity_df['equity']) / equity_df['equity'].cummax()

    metrics = {'total_return': float(total_return), 'sharpe': float(sharpe if pd.notna(sharpe) else 0.0), 'max_drawdown': float(drawdown.max())}
    trades_df = pd.DataFrame(trades)
    return {'equity': equity_df, 'trades': trades_df, 'metrics': metrics}
