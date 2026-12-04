# news-image-20261204-entry

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/bangfadli121-arch/news-image-20261204-entry/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/bangfadli121-arch/news-image-20261204-entry/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A one-image front page of **THE WORLD** newspaper summing up Friday
4 December 2026 in world news. The page is drawn procedurally with
Pillow — no network, no external assets — and renders deterministically.

## The eight stories

1. **Russia strikes Ukraine, killing 25** — Kyiv's opera house was hit
   and the German embassy damaged. *(BBC, The New York Times)*
2. **Mauritania** — 224 dead as a migrant boat capsized; the vessel
   carried 395 people from Senegal to the Canary Islands and sank near
   Nouadhibou on 1 December; only 171 survived. *(BBC)*
3. **South Africa** — 122 bodies found in Cape Town in a funeral fraud
   investigation; families were given fake cremation certificates, 30
   bodies identified, four fraud cases opened. *(BBC, Cape Times)*
4. **Arabian Sea** — EU forces boarded a suspected Russian "shadow
   fleet" tanker; BBC Verify found the vessel also has long-standing
   links to Iran. *(BBC)*
5. **Space** — China tested a new space weapon in orbit, the Pentagon
   said; the test took place in October and the disclosure led coverage
   on 4 December. *(BBC, NBC News)*
6. **The Hague** — Rodrigo Duterte's drug-war murder trial opened at
   the ICC; victims' families watched from Manila.
   *(BBC, The New York Times)*
7. **Spain** — the final overseas vote count opened (4–7 Dec) after
   the PP–Vox election win ended eight years of Pedro Sánchez's rule.
   *(Al Jazeera, The Times)*
8. **Gaza** — a storm flooded 20,000 tents, spreading sewage as
   hospitals suspended services. *(NBC News)*

## Run it

```sh
python3 build.py
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`build.py` renders `entry.png` (1024x1024 RGB). `main.py` copies it to
`$MAKEFUN_OUTPUT_DIR` (default `/output/entry.png`). `main.py` uses only
the standard library.
