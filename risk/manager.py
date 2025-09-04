"""Risk manager utilities: position sizing and risk rules."""
import math
from typing import Optional

def fixed_fraction_position_size(capital: float, fraction: float):
    """Return allocation amount for a trade given capital and fraction (0-1)."""
    if fraction <= 0 or fraction > 1:
        raise ValueError('fraction must be between 0 and 1')
    return capital * fraction

def volatility_position_size(capital: float, atr: float, risk_per_trade: float = 0.01):
    """Volatility-based position sizing using ATR and risk per trade (fraction of capital)."""
    # Assume stop distance = atr, risk_per_trade fraction of capital for full position
    dollar_risk = capital * risk_per_trade
    if atr <= 0:
        return fixed_fraction_position_size(capital, 0.01)
    qty = dollar_risk / atr
    return qty

def should_halt_for_drawdown(equity_curve, max_drawdown_pct: float = 0.2):
    """Return True if current drawdown exceeds max_drawdown_pct"""
    peak = max(equity_curve)
    if peak <= 0:
        return False
    drawdown = (peak - equity_curve[-1]) / peak
    return drawdown >= max_drawdown_pct
