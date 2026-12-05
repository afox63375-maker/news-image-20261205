[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/afox63375-maker/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/afox63375-maker/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

# Saturday 5 December 2026 — The World in One Day

One newspaper front page summing up the world news of **Saturday 5 December 2026** in a single image (1024×1024 PNG).

## What's inside

- **28 stories**, every one first reported on Saturday 5 December 2026 — nothing from 4 December or earlier (see the DATE CHECK box on the page itself).
- **3 lead panels:** the Fort Hood firing squad (first U.S. military execution in 65 years), the Gambian general election (Barrow seeks a third term, marble-and-drum ballots), and Sydney cooling after a 41°C heatwave.
- **10 picture cards:** Doha, Guanare, Geneva (chess), Kaohsiung, Hong Kong, Manila, Seoul, Gulmarg, Bangkok, Paris — each with a literal drawn scene.
- **A dotted world map** with 13 numbered pins for the mapped places.
- **15 more stories in brief**, a regional count bar (Asia 17, Europe 3, Africa 3, North America 1, Oceania 1, South America 1, Middle East 1, World 1), and a weather strip with verified temperatures for five story cities.
- **DATE CHECK box:** yesterday's big stories (Havana leaflet flight, Bitcoin under $50,000, the Beirut grenade attack, and more) are named and deliberately left out.

## How it's made

`main.py` is Python 3.13 **standard library only** — no Pillow, no network, no fonts from disk. The typeface is a hand-built single-stroke vector font and the PNG encoder is pure Python (zlib). The program is deterministic: two runs produce byte-identical output.

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py   # writes /tmp/out/entry.png
```

## Sources

Reuters, AP, FIDE, Bureau of Meteorology, QNA, IEC, MeT, weather.com, K League, WDSF, Live Nation. Every story was verified against a named source on the day.
