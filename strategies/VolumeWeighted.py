import backtrader as bt

from strategies.StrategyBase import StrategyBase
from strategies.constants import default_strategy_params


class VolumeWeighted(StrategyBase):
    _params = dict(
        vwap_period=20,
        volume_period=5,
        volume_multiplier=1.5,
    )
    params = {**default_strategy_params, **_params}

    def __init__(self):
        super().__init__()
        self.vwap = VWAP(period=self.p.vwap_period)
        self.volume = self.datas[0].volume
        self.vol_sma = bt.ind.SMA(self.volume, period=self.p.volume_period)
        self.crossover = bt.ind.CrossOver(self.datas[0].close, self.vwap)

    def next(self):
        if len(self) < max(self.p.vwap_period, self.p.volume_period):
            return

        current_volume = self.volume[0]
        avg_volume = self.vol_sma[0]
        volume_threshold = avg_volume * self.p.volume_multiplier
        volume_increasing = current_volume > self.volume[-1]

        if not self.position:
            if (self.crossover > 0 and
                current_volume > volume_threshold and
                volume_increasing):
                self.buy(size=self._get_buy_size())
        else:
            if (self.crossover < 0 or
                current_volume < avg_volume):
                self.close()


class VWAP(bt.Indicator):
    lines = ('vwap',)
    params = (('period', 20),)

    def __init__(self):
        self.addminperiod(self.p.period)
        self.cum_price_volume = 0.0
        self.cum_volume = 0.0
        self.plotinfo.plotname = 'VWAP'

    def next(self):
        price = self.data.close[0]
        volume = self.data.volume[0]

        if len(self) % self.p.period == 1:
            self.cum_price_volume = 0.0
            self.cum_volume = 0.0

        self.cum_price_volume += price * volume
        self.cum_volume += volume

        if self.cum_volume > 0:
            self.lines.vwap[0] = self.cum_price_volume / self.cum_volume
        else:
            self.lines.vwap[0] = price