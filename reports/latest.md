# Pressure lab, 1 recorded day(s): 2026-12-07

| id | rule | n | days | win % | avg pts | avg Rs/lot | verdict |
|---|---|---|---|---|---|---|---|
| P1 | SHORT_COVERING + vol>=3x (5min bars) -> sell ATM PE, hold 15m | 2 | 1 | 100.0 | 12.9 | 839 | COLLECTING |
| P2 | LONG_BUILDUP + vol>=3x (5min bars) -> sell ATM PE, hold 15m | 1 | 1 | 0.0 | -10.14 | -659 | COLLECTING |
| P3 | SHORT_BUILDUP + vol>=3x (5min bars) -> sell ATM CE, hold 15m | 1 | 1 | 0.0 | -39.75 | -2584 | COLLECTING |
| P4 | LONG_UNWINDING + vol>=3x (5min bars) -> sell ATM CE, hold 15m | 0 | 0 |  |  |  | COLLECTING |
| P5 | SHORT_COVERING + vol>=3x (5min bars) -> sell ATM PE, hold 30m | 1 | 1 | 100.0 | 27.42 | 1782 | COLLECTING |
| P6 | SHORT_COVERING + vol>=2x (5min bars) -> sell ATM PE, hold 15m | 2 | 1 | 100.0 | 12.9 | 839 | COLLECTING |
| P7 | SHORT_COVERING + vol>=3x (1min bars) -> sell ATM PE, hold 15m | 3 | 1 | 100.0 | 11.54 | 750 | COLLECTING |
| P8 | SHORT_BUILDUP + vol>=3x (1min bars) -> sell ATM CE, hold 15m | 3 | 1 | 66.7 | -3.62 | -235 | COLLECTING |
| P9 | SHORT_COVERING + vol>=3x (5min bars) -> sell ATM PE, hold 15m | 0 | 0 |  |  |  | COLLECTING |
| P10 | SHORT_COVERING + vol>=3x (5min bars) -> sell ATM PE, hold 15m | 2 | 1 | 100.0 | 12.9 | 839 | COLLECTING |
| P11 | SHORT_BUILDUP + vol>=3x (5min bars) -> sell ATM CE, hold 15m | 1 | 1 | 0.0 | -39.75 | -2584 | COLLECTING |
| C1 | ANY + vol>=0x (5min bars) -> sell ATM PE, hold 15m | 62 | 1 | 43.5 | 1.38 | 90 | NO EDGE YET |

PROMISING needs at least 30 trades, a t-statistic above a bar that rises with the number of hypotheses on the board, and a positive result in both halves. Nothing here is a trading signal until it earns PROMISING over many days.

## Futures pressure states on 2026-12-07 (5-minute bars)

| bar close | price | d px % | d OI % | vol x | state | book imb |
|---|---|---|---|---|---|---|
| 13:30 | 25890.0 | -0.04 | +0.019 | 0.5 | NEUTRAL | -0.32 |
| 13:35 | 25889.6 | -0.00 | +0.013 | 0.9 | NEUTRAL | -0.14 |
| 13:40 | 25886.0 | -0.01 | +0.027 | 0.2 | NEUTRAL | +0.07 |
| 13:45 | 25894.2 | +0.03 | -0.073 | 0.5 | NEUTRAL | -0.33 |
| 13:50 | 25875.0 | -0.07 | -0.007 | 0.4 | NEUTRAL | +0.13 |
| 13:55 | 25890.0 | +0.06 | -0.022 | 0.8 | SHORT_COVERING | +0.35 |
| 14:00 | 25873.0 | -0.07 | +0.000 | 1.6 | NEUTRAL | +0.29 |
| 14:05 | 25865.0 | -0.03 | -0.062 | 2.3 | NEUTRAL | +0.47 |
| 14:10 | 25895.0 | +0.12 | -0.011 | 2.1 | NEUTRAL | -0.15 |
| 14:15 | 25890.2 | -0.02 | +0.017 | 1.0 | NEUTRAL | -0.22 |
| 14:20 | 25875.0 | -0.06 | -0.007 | 0.7 | NEUTRAL | +0.28 |
| 14:25 | 25875.0 | +0.00 | -0.016 | 0.4 | NEUTRAL | -0.20 |
| 14:30 | 25868.0 | -0.03 | -0.019 | 0.5 | NEUTRAL | +0.59 |
| 14:35 | 25875.8 | +0.03 | +0.001 | 0.4 | NEUTRAL | -0.10 |
| 14:40 | 25878.9 | +0.01 | +0.008 | 0.5 | NEUTRAL | +0.19 |
| 14:45 | 25883.2 | +0.02 | -0.004 | 1.7 | NEUTRAL | -0.21 |
| 14:50 | 25930.0 | +0.18 | -0.050 | 10.6 | SHORT_COVERING | -0.10 |
| 14:55 | 25920.0 | -0.04 | +0.066 | 3.9 | NEUTRAL | +0.20 |
| 15:00 | 25973.1 | +0.20 | -0.057 | 4.6 | SHORT_COVERING | -0.71 |
| 15:05 | 25979.9 | +0.03 | +0.066 | 2.2 | NEUTRAL | +0.01 |
| 15:10 | 26004.0 | +0.09 | -0.181 | 2.7 | SHORT_COVERING | +0.22 |
| 15:15 | 25986.0 | -0.07 | +0.116 | 0.7 | SHORT_BUILDUP | +0.69 |
| 15:20 | 25994.5 | +0.03 | -0.006 | 0.4 | NEUTRAL | -0.06 |
| 15:25 | 25996.9 | +0.01 | -0.037 | 0.6 | NEUTRAL | +0.04 |
| 15:30 | 25995.0 | -0.01 | +0.048 | 0.2 | NEUTRAL | -0.58 |
