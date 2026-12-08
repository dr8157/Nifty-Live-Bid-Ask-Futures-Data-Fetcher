# Pressure lab, 2 recorded day(s): 2026-12-07, 2026-12-08

| id | rule | n | days | win % | avg pts | avg Rs/lot | verdict |
|---|---|---|---|---|---|---|---|
| P1 | SHORT_COVERING + vol>=3x (5min bars) -> sell ATM PE, hold 15m | 2 | 1 | 100.0 | 12.9 | 839 | COLLECTING |
| P2 | LONG_BUILDUP + vol>=3x (5min bars) -> sell ATM PE, hold 15m | 2 | 2 | 0.0 | -12.92 | -840 | COLLECTING |
| P3 | SHORT_BUILDUP + vol>=3x (5min bars) -> sell ATM CE, hold 15m | 1 | 1 | 0.0 | -39.75 | -2584 | COLLECTING |
| P4 | LONG_UNWINDING + vol>=3x (5min bars) -> sell ATM CE, hold 15m | 0 | 0 |  |  |  | COLLECTING |
| P5 | SHORT_COVERING + vol>=3x (5min bars) -> sell ATM PE, hold 30m | 1 | 1 | 100.0 | 27.42 | 1782 | COLLECTING |
| P6 | SHORT_COVERING + vol>=2x (5min bars) -> sell ATM PE, hold 15m | 2 | 1 | 100.0 | 12.9 | 839 | COLLECTING |
| P7 | SHORT_COVERING + vol>=3x (1min bars) -> sell ATM PE, hold 15m | 4 | 2 | 100.0 | 11.63 | 756 | COLLECTING |
| P8 | SHORT_BUILDUP + vol>=3x (1min bars) -> sell ATM CE, hold 15m | 3 | 1 | 66.7 | -3.62 | -235 | COLLECTING |
| P9 | SHORT_COVERING + vol>=3x (5min bars) + imb_min=0.0 -> sell ATM PE, hold 15m | 0 | 0 |  |  |  | COLLECTING |
| P10 | SHORT_COVERING + vol>=3x (5min bars) + imb_max=0.0 -> sell ATM PE, hold 15m | 2 | 1 | 100.0 | 12.9 | 839 | COLLECTING |
| P11 | SHORT_BUILDUP + vol>=3x (5min bars) + imb_max=0.0 -> sell ATM CE, hold 15m | 1 | 1 | 0.0 | -39.75 | -2584 | COLLECTING |
| P12 | SHORT_COVERING + vol>=3x (5min bars) + oip_min=0.2 -> sell ATM PE, hold 15m | 2 | 1 | 100.0 | 12.9 | 839 | COLLECTING |
| P13 | SHORT_COVERING + vol>=3x (5min bars) + oip_max=-0.2 -> sell ATM PE, hold 15m | 0 | 0 |  |  |  | COLLECTING |
| P14 | SHORT_BUILDUP + vol>=3x (5min bars) + oip_max=-0.2 -> sell ATM CE, hold 15m | 1 | 1 | 0.0 | -39.75 | -2584 | COLLECTING |
| P15 | SHORT_BUILDUP + vol>=3x (5min bars) + oip_min=0.2 -> sell ATM CE, hold 15m | 0 | 0 |  |  |  | COLLECTING |
| P16 | ANY + vol>=2x (5min bars) + oip_min=0.5 -> sell ATM PE, hold 15m | 8 | 2 | 62.5 | 4.7 | 306 | COLLECTING |
| P17 | ANY + vol>=2x (5min bars) + oip_max=-0.5 -> sell ATM CE, hold 15m | 4 | 2 | 0.0 | -16.83 | -1094 | COLLECTING |
| P18 | LONG_BUILDUP + vol>=2x (5min bars) + va=ABOVE -> sell ATM PE, hold 15m | 2 | 2 | 0.0 | -12.92 | -840 | COLLECTING |
| P19 | LONG_UNWINDING + vol>=2x (5min bars) + va=BELOW -> sell ATM CE, hold 15m | 0 | 0 |  |  |  | COLLECTING |
| P20 | ANY + vol>=2x (5min bars) + dskew_min=0.3 -> sell ATM PE, hold 15m | 2 | 2 | 100.0 | 25.76 | 1675 | COLLECTING |
| P21 | ANY + vol>=2x (5min bars) + dskew_max=-0.3 -> sell ATM CE, hold 15m | 2 | 1 | 0.0 | -5.79 | -377 | COLLECTING |
| C1 | ANY + vol>=0x (5min bars) -> sell ATM PE, hold 15m | 107 | 2 | 52.3 | 1.05 | 68 | NO EDGE YET |

PROMISING needs at least 30 trades, a t-statistic above a bar that rises with the number of hypotheses on the board, and a positive result in both halves. Nothing here is a trading signal until it earns PROMISING over many days.

## Futures pressure states on 2026-12-08 (5-minute bars)

| bar close | price | d px % | d OI % | vol x | state | book imb | strike-OI | profile | book intent |
|---|---|---|---|---|---|---|---|---|---|
| 13:30 | 26189.0 | +0.07 | -0.031 | 0.4 | SHORT_COVERING | +0.12 | -0.31 | INSIDE | +nan |
| 13:35 | 26165.0 | -0.09 | -0.026 | 0.3 | LONG_UNWINDING | +0.19 | -1.00 | BELOW | +nan |
| 13:40 | 26161.0 | -0.02 | -0.008 | 1.2 | NEUTRAL | -0.01 | -0.47 | BELOW | +nan |
| 13:45 | 26183.1 | +0.08 | +0.032 | 0.6 | LONG_BUILDUP | -0.16 | -0.41 | INSIDE | +nan |
| 13:50 | 26152.6 | -0.12 | +0.017 | 0.5 | NEUTRAL | +0.04 | -1.00 | BELOW | +nan |
| 13:55 | 26175.0 | +0.09 | +0.047 | 0.4 | LONG_BUILDUP | +0.05 | +0.16 | INSIDE | +nan |
| 14:00 | 26174.9 | -0.00 | +0.058 | 1.0 | NEUTRAL | +0.08 | +0.05 | INSIDE | +nan |
| 14:05 | 26156.3 | -0.07 | +0.019 | 0.9 | NEUTRAL | +0.12 | -1.00 | BELOW | -1.00 |
| 14:10 | 26157.0 | +0.00 | +0.058 | 1.0 | NEUTRAL | -0.09 | -1.00 | BELOW | +nan |
| 14:15 | 26172.1 | +0.06 | +0.050 | 2.0 | LONG_BUILDUP | -0.17 | +1.00 | INSIDE | +nan |
| 14:20 | 26151.3 | -0.08 | +0.001 | 1.4 | NEUTRAL | -0.41 | -0.53 | BELOW | +nan |
| 14:25 | 26133.6 | -0.07 | +0.067 | 2.6 | SHORT_BUILDUP | +0.23 | -1.00 | BELOW | +nan |
| 14:30 | 26146.1 | +0.05 | +0.088 | 1.4 | LONG_BUILDUP | +0.48 | +0.99 | BELOW | +nan |
| 14:35 | 26165.8 | +0.08 | +0.067 | 0.9 | LONG_BUILDUP | +0.53 | +0.22 | INSIDE | -1.00 |
| 14:40 | 26159.3 | -0.02 | +0.040 | 0.5 | NEUTRAL | -0.24 | -1.00 | INSIDE | +1.00 |
| 14:45 | 26157.0 | -0.01 | +0.116 | 0.7 | NEUTRAL | +0.14 | -0.36 | INSIDE | +0.19 |
| 14:50 | 26156.2 | -0.00 | +0.070 | 0.6 | NEUTRAL | +0.36 | -0.36 | INSIDE | +nan |
| 14:55 | 26134.0 | -0.08 | +0.008 | 0.6 | NEUTRAL | +0.04 | -1.00 | INSIDE | +nan |
| 15:00 | 26147.2 | +0.05 | +0.142 | 1.5 | LONG_BUILDUP | +0.42 | -0.98 | INSIDE | -1.00 |
| 15:05 | 26116.8 | -0.12 | +0.153 | 3.5 | SHORT_BUILDUP | +0.56 | -1.00 | INSIDE | +nan |
| 15:10 | 26129.9 | +0.05 | +0.006 | 1.7 | NEUTRAL | +0.38 | +0.30 | INSIDE | -1.00 |
| 15:15 | 26125.0 | -0.02 | +0.052 | 0.8 | NEUTRAL | +0.24 | -0.33 | BELOW | +nan |
| 15:20 | 26112.9 | -0.05 | +0.081 | 1.1 | SHORT_BUILDUP | +0.62 | -1.00 | BELOW | -1.00 |
| 15:25 | 26107.0 | -0.02 | -0.030 | 0.8 | NEUTRAL | +0.18 | -1.00 | BELOW | -1.00 |
| 15:30 | 26103.0 | -0.02 | -0.013 | 0.4 | NEUTRAL | +0.24 | +nan | BELOW | +nan |
