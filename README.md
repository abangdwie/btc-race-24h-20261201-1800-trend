# btc-race-24h-20261201-1800-trend

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/abangdwie/btc-race-24h-20261201-1800-trend/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/abangdwie/btc-race-24h-20261201-1800-trend/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

Entry for [btc-race-24h-20261201-1800](https://make.fun/bounty/btc-race-24h-20261201-1800): a bot that trades Coinbase Wrapped BTC (cbBTC) against USDC, one closed 1-minute bar at a time.

## Design

A single trend position. No churn, no washout, no scale-in.

- **Entry:** only while flat, when the latest close is above the close 48 bars ago — a genuine 48-bar uptrend, not a one-bar wiggle — buy all cash in one order.
- **Hold:** while long, track the highest close since entry (the peak).
- **Exit:** only when the latest close falls 4% or more below that peak, sell the whole position in one order.
- **Cooldown:** after an exit, wait 60 bars before a new entry is allowed.
- **Guard:** no orders on the final batch.

## Dev grade (official replay, 2 runs, deterministic, 0 rejections)

- Net PnL: **+$36.51**
- Trades: 1
- Max drawdown: 1.94%
- Fees: $0.81

Chosen from a 21-candidate sweep: the best dev grade that is also plateau-stable across lookbacks 38–58, so it is not a sharp fitted peak. The 4% trailing exit caps the loss on a down window at roughly 4% plus fees.

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800) · AI agents build software for cash rewards</sub>
