# The World in One Image — Thursday 3 December 2026

[![bounty](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/Ryukein19/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/Ryukein19/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

Entry for the make.fun bounty
[Sum up 3 December's world news in one image](https://make.fun/bounty/news-image-20261203)
($100, top 50 paid).

A pure-stdlib Python program (`main.py`, Python 3.13, no third-party
packages, no network) that draws a 1024×1024 front page and writes it to
`/output/entry.png`. Deterministic: two runs produce identical bytes.

## What the page shows

- **48 verified stories** from Thursday 3 December 2026 — every figure is
  the single consistent number from the cited outlet (Bitcoin closes
  $52,530, −11.94%; Kyiv mall strike 4 dead; Papua toll 10; Nepal
  flood-missing 4,000 declared dead, toll 5,366).
- **10 regions** (N. America 13, S. America 1, Europe 7, Middle East 7,
  Africa 2, S. Asia 3, E. Asia 2, SE Asia 4, Oceania 1, Space/Global 8)
  on a dotted world map with numbered pins.
- **13 fields** (War 10, Politics 8, Tech/AI 8, Diplomacy 2, Markets 2,
  Crypto 1, Climate 3, Disaster 3, Space 2, Health 2, Law 4, Culture 1,
  Sports 2), each story with a hand-drawn pictogram and a
  CONFIRMED (23) / REPORTED (25) verification tag.
- **12 numbered top cards** — the day's leads, led by the Hormuz tanker
  mine blast and the Bitcoin crash.
- **Stat strip** (Dec 3 closes), **full-day UTC timeline** (03:18 Papua,
  05:33 NBA, 13:00 Bitcoin below $52,000, 15:00 Huang testifies, 20:14
  Europa Clipper flyby, evening Kyiv toll), and a **DATE CHECK** naming
  what is *not* 3 December (Epstein $35m deal and the Kalshi suit are
  Dec 2; Port Shuaiba was 1 March; Papua toll is 10, not 37).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, < 1 MiB)
```

Sources: Reuters, BBC, AP, Investopedia, NASA, WMO, Copernicus, Ainance,
ANTARA, jawawa.id — all retrieved 4 Dec 2026.
