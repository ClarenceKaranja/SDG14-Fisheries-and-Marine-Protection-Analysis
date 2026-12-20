"""Turn the raw World Bank files into the results tables and the dashboard data.

Run from anywhere:  python src/build.py
"""
import json

import pandas as pd

import worldbank as wb

WILD, FARMED, MARINE = "ER.FSH.CAPT.MT", "ER.FSH.AQUA.MT", "ER.MRN.PTMR.ZS"
BASE, LAST, MARINE_YEAR = 2000, 2024, 2025


def producers(wild, farmed, people):
    """Each country's wild catch and farmed output, then and now, in thousand tonnes."""
    table = pd.DataFrame({"country": people["name"], "wild_then": wild[BASE], "wild": wild[LAST],
                          "farmed_then": farmed[BASE], "farmed": farmed[LAST]}).reindex(people.index)
    table = table.dropna(subset=["wild", "farmed"])
    table["farmed_share"] = 100 * table["farmed"] / (table["wild"] + table["farmed"]).where(lambda t: t > 0)
    return table


def farmed_share(wild, farmed, year):
    """Share of all production that is farmed."""
    return 100 * farmed[year] / (wild[year] + farmed[year])


def main():
    """Build everything."""
    wild, farmed, marine = wb.load(WILD) / 1000, wb.load(FARMED) / 1000, wb.load(MARINE)
    people = wb.countries(WILD)
    table = producers(wild, farmed, people)
    sea = pd.DataFrame({"country": people["name"], "region": people["region"], "protected": marine[MARINE_YEAR]}).reindex(people.index).dropna()
    world_wild, world_farmed = wild.loc["WLD"], farmed.loc["WLD"]
    ahead = (world_farmed > world_wild)[lambda s: s].index
    head = {
        "last": LAST, "farmed_share": round(farmed_share(world_wild, world_farmed, LAST)), "farmed_share_2000": round(farmed_share(world_wild, world_farmed, BASE)),
        "wild_2000": round(world_wild[BASE] / 1000, 1), "wild_last": round(world_wild[LAST] / 1000, 1),
        "farmed_2000": round(world_farmed[BASE] / 1000, 1), "farmed_last": round(world_farmed[LAST] / 1000, 1),
        "ahead_since": int(min(ahead)), "china_share": round(100 * farmed.loc["CHN", LAST] / world_farmed[LAST]),
        "kenya_wild_2000": round(wild.loc["KEN", BASE]), "kenya_wild": round(wild.loc["KEN", LAST]), "kenya_farmed": round(farmed.loc["KEN", LAST]),
        "marine_year": MARINE_YEAR, "marine_world": round(float(marine.loc["WLD", MARINE_YEAR]), 1), "marine_countries": len(sea),
        "marine_30": int((sea["protected"] >= 30).sum()), "marine_under_1": int((sea["protected"] < 1).sum()), "marine_kenya": round(float(marine.loc["KEN", MARINE_YEAR]), 1),
    }
    head = {k: float(v) if isinstance(v, float) else int(v) for k, v in head.items()}

    series = wb.long_table({"wild": wild, "farmed": farmed, "marine": marine}, [*people.index, *wb.REGIONS], 2)
    wb.write_table("measures", series)
    wb.write_table("producers", table.round(2).rename_axis("code").reset_index())
    wb.write_table("marine_protection", sea.round(2).rename_axis("code").reset_index())
    wb.write_json(wb.ROOT / "results" / "headline.json", head)
    nested = wb.nest(series)
    wb.write_dashboard({
        "goal": 14, "head": head,
        "regions": {c: {"name": n, "s": nested[c]} for c, n in wb.REGIONS.items()},
        "countries": {c: {"name": r["name"], "region": r["region"], "s": nested.get(c, {})} for c, r in people.iterrows()},
    })
    print(json.dumps(head, indent=2))
    return table, sea


if __name__ == "__main__":
    main()
