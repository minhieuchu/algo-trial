import backtrader as bt

from strategies.StrategyBase import StrategyBase
from strategies.constants import default_strategy_params


class Momentum(StrategyBase):
    _params = dict(
        period=14,
        threshold=0.0,
        lookback=5,
    )
    params = {**default_strategy_params, **_params}

    def __init__(self):
        super().__init__()
        self.momentum = bt.ind.Momentum(period=self.p.period)
        self.momentum_history = self.momentum.lines.momentum

    def next(self):
        # Check if we have enough data
        if len(self) < self.p.period + self.p.lookback:
            return

        current_momentum = self.momentum[0]
        prev_momentum = self.momentum[-1]
        momentum_positive = all(self.momentum_history[-i] > self.p.threshold
                              for i in range(1, self.p.lookback + 1))

        if not self.position:
            if (current_momentum > self.p.threshold and
                current_momentum > prev_momentum and
                momentum_positive):
                self.buy(size=self._get_buy_size())
        else:
            if (current_momentum < self.p.threshold or
                current_momentum < prev_momentum):
                self.close()
