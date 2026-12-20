"""Check the published figures against the raw files, without using build.py.

Run:  python src/check.py
"""
import sys

from checklib import expect, finish, headline, opening, read, table, text


def main():
    """Run every check."""
    head, data = opening()
    wild, farmed, marine = read("ER.FSH.CAPT.MT"), read("ER.FSH.AQUA.MT"), read("ER.MRN.PTMR.ZS")
    real = data["countries"]
    expect(not set(real) & {"WLD", "SSF", "EUU", "HIC", "AFE"}, "no regional totals are counted as countries")

    wrong = points = 0
    for code, place in [*real.items(), *data["regions"].items()]:
        for key, source, scale in (("wild", wild, 1000), ("farmed", farmed, 1000), ("marine", marine, 1)):
            shown = place["s"].get(key, [])
            points += len(shown)
            wrong += len(shown) != len(source.get(code, {})) or any(abs(source[code][int(y)] / scale - v) > 0.0051 for y, v in shown)
    expect(not wrong and points > 20000, f"all {points} dashboard points match the raw files")

    off = [r["code"] for r in table("producers") if abs(float(r["wild"]) - wild[r["code"]][2024] / 1000) > 0.0051
           or abs(float(r["farmed"]) - farmed[r["code"]][2024] / 1000) > 0.0051]
    expect(not off, "the producers table matches the raw files")

    w, f, sea = wild["WLD"], farmed["WLD"], {c: marine[c][2025] for c in real if 2025 in marine.get(c, {})}
    ahead = min(y for y in w if f[y] > w[y])
    expect(all(f[y] > w[y] for y in w if y >= ahead), f"farming has stayed ahead every year since {ahead}")
    headline(head, {
        "last": max(w), "farmed_share": 100 * f[2024] / (w[2024] + f[2024]), "farmed_share_2000": 100 * f[2000] / (w[2000] + f[2000]),
        "wild_2000": w[2000] / 1e6, "wild_last": w[2024] / 1e6, "farmed_2000": f[2000] / 1e6, "farmed_last": f[2024] / 1e6,
        "ahead_since": ahead, "china_share": 100 * farmed["CHN"][2024] / f[2024],
        "kenya_wild_2000": wild["KEN"][2000] / 1e3, "kenya_wild": wild["KEN"][2024] / 1e3, "kenya_farmed": farmed["KEN"][2024] / 1e3,
        "marine_year": max(marine["WLD"]), "marine_world": marine["WLD"][2025], "marine_countries": len(sea),
        "marine_30": sum(v >= 30 for v in sea.values()), "marine_under_1": sum(v < 1 for v in sea.values()), "marine_kenya": marine["KEN"][2025],
    }, {k: 0.51 for k in ("farmed_share", "farmed_share_2000", "china_share", "kenya_wild_2000", "kenya_wild", "kenya_farmed")})

    claim = (f"Farms now produce more than the wild catch: {head['farmed_share']} of every 100 kilograms of fish and seaweed "
             f"produced in {head['last']} were farmed, up from {head['farmed_share_2000']} in 2000.")
    protected = (f"Of {head['marine_countries']} countries and territories, {head['marine_30']} had reached 30% of their own waters "
                 f"and {head['marine_under_1']} had protected less than 1%.")
    for path in ("dashboard/index.html", "README.md"):
        expect(claim in text(path), f"{path} states the computed finding")
        expect(protected in text(path) and f"{head['marine_world']}% of national waters" in text(path), f"{path} states the computed protection figures")
        expect(f"{head['wild_2000']} million tonnes in 2000 and {head['wild_last']} million in 2024" in text(path), f"{path} states the computed catch")
    return finish()


if __name__ == "__main__":
    sys.exit(main())
