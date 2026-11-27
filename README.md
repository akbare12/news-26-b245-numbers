[![news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b245-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b245-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

# The World in One Day — Thursday 26 November 2026

A newspaper front page summing up 26 November 2026 in one image
(1024×1024, 36 stories across 7 regions), built for the make.fun
bounty [news-image-20261126](https://make.fun/bounty/news-image-20261126).

## The day

- **Macy's 100th Thanksgiving parade postponed** — the first weather
  delay ever, moved to Saturday 28 Nov as 60 mph gusts hit New York.
- **IRGC claims two tankers hit by mines in Hormuz** — a supertanker
  carrying 2M barrels, claim unverified; Brent $93.8.
- **Markets rebound as the Trump tariff salvo lands soft** — STOXX 600
  +1.6% as levies on 14 partners, China 20%, will not stack on July
  tariffs.

Plus 33 more stories: Gaza, Kyiv, Bogor (13 dead, 13 missing), the
Netanyahu trial, Kim Jong Un's nuclear tour, the FCC clearing 1M
SpaceX satellites, UK migration at 77,000, and a dated map with
numbered pins — with a red-bordered DATE CHECK box listing the big
stories that are *not* 26 November (COP31 22 Nov, Cairo tanker
25 Nov, UK energy +26% 25 Nov, Belgium strike 23 Nov, Shenzhen
summit 19 Nov). Every fact was checked against the 26 November
canon (Reuters / AP / BBC / CNN / NPR) before drawing.

## How it is built

- `gen.py` (Pillow, build time only) draws the whole front page from
  the verified 26 November canon and writes `entry.png`.
- `main.py` is standard library only: it copies `entry.png` into
  `MAKEFUN_OUTPUT_DIR` with `shutil.copyfile`, nothing else.

## Run it

```sh
python3 gen.py            # renders entry.png (1024x1024, <1 MiB)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # copies entry.png to out/
```

Repository: [akbare12/news-26-b245-numbers](https://github.com/akbare12/news-26-b245-numbers)
