from risk.manager import fixed_fraction_position_size, volatility_position_size, should_halt_for_drawdown

def test_risk_manager():
    assert fixed_fraction_position_size(100000, 0.1) == 10000
    qty = volatility_position_size(100000, 2.0, 0.01)
    assert qty > 0
    assert should_halt_for_drawdown([100,90,80], 0.1) == True
