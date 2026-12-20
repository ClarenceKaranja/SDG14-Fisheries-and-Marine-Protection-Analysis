# SDG 14: Where do our fish come from?

An interactive dashboard on wild catch, fish farming and protected seas. Part of a series with one project for each Sustainable Development Goal.

**Finding.** Farms now produce more than the wild catch: 60 of every 100 kilograms of fish and seaweed produced in 2024 were farmed, up from 31 in 2000.

![Two charts. Left: the world's wild catch has been level since the 1990s while farmed production has passed it. Right: the share of national waters that is protected in East African coastal countries and the world, against 30%.](results/catch_and_protection.png)

## Open the dashboard

Download the project and open `dashboard/index.html` in a browser. It needs no server and no internet connection. You can:

- guess how much of the world's fish and seaweed is farmed, then check
- follow wild catch and farming in any country since 1960
- see the biggest producers
- see how much of its waters each country protects

## Problem

SDG 14 aims to protect the oceans and use them without exhausting them. This project asks where fish now come from, and how much of the sea is protected.

## Key findings

- Worldwide, the wild catch was 96.2 million tonnes in 2000 and 94.4 million in 2024. Farmed production rose from 43.1 to 141.4 million tonnes and has been ahead since 2013.
- China grows 58% of the farmed total.
- Kenya's wild catch fell from 219,000 tonnes in 2000 to 140,000 in 2024. Farming added 35,000 tonnes.
- In 2025, 17.5% of national waters were protected. Of 174 countries and territories, 17 had reached 30% of their own waters and 72 had protected less than 1%. Kenya had protected 0.7%.

## Data and ethics

| Series | World Bank code | Original source |
|---|---|---|
| Wild catch, tonnes | `ER.FSH.CAPT.MT` | FAO |
| Farmed production, tonnes | `ER.FSH.AQUA.MT` | FAO |
| Protected waters, share of territorial waters | `ER.MRN.PTMR.ZS` | Protected Planet (UNEP-WCMC) |

Licence: CC BY 4.0, as stated in the World Bank's record for each series. Download date, web address and checksum for each file are in [`data/sources.json`](data/sources.json).

The data are national and regional totals, with no personal information. Limits to keep in mind:

- Both production series include lakes and rivers, and farmed production includes seaweed and other water plants.
- Countries report their own catch. Illegal and unreported fishing is not included.
- A steady catch does not mean healthy fish stocks. These data do not cover stocks.
- Protected waters have legal status. The data do not show how well they are guarded, and figures can fall when records are corrected.
- The 30% goal (Target 3 of the Kunming-Montreal Global Biodiversity Framework) is for the world as a whole, not for each country.

## Methods

1. **Farmed share.** Farmed production divided by wild catch plus farmed production.
2. **Protection.** Countries and territories counted against 30% and 1% of their waters in 2025.
3. **No forecast.** Catches depend on fish stocks and quotas that these data do not hold.

## Reproduce it

Python 3.13.

```
pip install -r requirements.txt
python src/build.py
python src/check.py
```

`build.py` rebuilds every table and the dashboard data from the files in `data/raw`. `check.py` recalculates the published figures with separate code and confirms they match. To refresh the data, run `python src/download_data.py` first; newer files will change the results. [`notebooks/main.ipynb`](notebooks/main.ipynb) walks through the analysis.

## Future improvements

- Separate fish from seaweed, and the sea from lakes and rivers, with FAO's detailed files.
- Add the health of fish stocks.

Author: Clarence Karanja
