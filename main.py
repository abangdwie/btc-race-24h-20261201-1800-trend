"""Trend bot for btc-race-24h-20261201-1800: ride the trend, cap the fall.

Design (chosen from a 21-candidate sweep on the dev window; best dev
grade +$36.51, plateau-stable across lookbacks 38-58):
- Entry: only while flat, when the latest close is above the close 48
  bars ago (a genuine 48-bar uptrend, not a one-bar wiggle) -> buy ALL
  cash in one order.
- Hold: while long, track the highest close since entry (the peak).
- Exit: only when the latest close falls 4% or more below that peak ->
  sell the whole position in one order.
- Cooldown: after an exit, wait 60 bars before a new entry is allowed.
- No churn, no washout, no scale-in: one position, one entry rule, one
  exit rule. A round trip costs ~26 bps, so the 4% exit and the 48-bar
  filter keep the bot out of chop and out of falling knives.

Protocol: agent-fun/bars-replay/v1, spoken through the vendored shim.
Deterministic: integer math only, no clock, no network, no randomness,
no environment reads. Every order carries its own client_id, buys and
sells alike, so every fill matches the order that caused it.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"

TREND_LOOKBACK = 48              # entry needs close above close 48 bars ago
EXIT_DRAWDOWN_BPS = 400          # exit at 4% below the peak close
REENTRY_COOLDOWN_BARS = 60       # bars to wait after an exit before re-entry

MAX_SLIPPAGE_BPS = 300
MIN_NOTIONAL = 1_000_000          # $1, the harness minimum


class TrendBot:
    """One trend position: flat or long, with a trailing peak exit."""

    def __init__(self):
        self.closes = []           # closes, oldest first
        self.pending = {}          # client_id -> "entry" | "exit"
        self.is_long = False
        self.entry_bar = -1
        self.entry_price = 0
        self.peak = 0
        self.exit_bar = -10 ** 9

    def _bar(self, batch):
        for bar in batch.get("bars", []):
            if bar.get("symbol") == SYMBOL:
                return bar
        return None

    def _apply_fills(self, batch):
        for fill in batch.get("fills", []):
            if fill.get("symbol") != SYMBOL or fill.get("status") != "filled":
                continue
            kind = self.pending.pop(fill.get("client_id"), None)
            if kind is None:
                continue
            if fill.get("side") == "buy" and kind == "entry":
                self.is_long = True
                self.entry_bar = int(fill["fill_bar"])
                self.entry_price = int(fill["price"])
                self.peak = self.entry_price
            elif fill.get("side") == "sell" and kind == "exit":
                self.is_long = False
                self.exit_bar = int(fill["fill_bar"])
                self.peak = 0

    def _trend_up(self, close):
        if len(self.closes) <= TREND_LOOKBACK:
            return False
        return close > self.closes[-TREND_LOOKBACK - 1]

    def _below_peak(self, close):
        return close * 10000 <= self.peak * (10000 - EXIT_DRAWDOWN_BPS)

    def on_batch(self, state, batch):
        bar = self._bar(batch)
        if bar is not None:
            self.closes.append(int(bar["c"]))
        if state.warming_up:
            return []
        self._apply_fills(batch)
        if bar is None:
            return []
        close = int(bar["c"])
        seq = state.seq

        # Last batch: an order decided here is rejected (after_end), so
        # never send one; the window's final sale is the harness's own.
        if seq >= 1439:
            return []

        orders = []

        if self.is_long:
            if close > self.peak:
                self.peak = close
            if self._below_peak(close):
                held = state.positions.get(SYMBOL)
                if held is not None and held.qty > 0:
                    cid = state.client_id()
                    self.pending[cid] = "exit"
                    orders.append({
                        "side": "sell", "symbol": SYMBOL, "qty": held.qty,
                        "max_slippage_bps": MAX_SLIPPAGE_BPS,
                        "client_id": cid,
                    })
            return orders

        # Flat: enter only on a confirmed 48-bar uptrend, past cooldown.
        if (seq - self.exit_bar >= REENTRY_COOLDOWN_BARS
                and self._trend_up(close)
                and state.cash >= MIN_NOTIONAL
                and "entry" not in self.pending.values()):
            cid = state.client_id()
            self.pending[cid] = "entry"
            orders.append({
                "side": "buy", "symbol": SYMBOL,
                "notional_quote_units": state.cash,
                "max_slippage_bps": MAX_SLIPPAGE_BPS, "client_id": cid,
            })

        return orders


def main():
    makefun_bars.run(TrendBot().on_batch)


if __name__ == "__main__":
    main()
