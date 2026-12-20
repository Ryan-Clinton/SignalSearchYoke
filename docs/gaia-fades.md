# Stars that faded with no known reason

    python tools/gaia_fades.py list       # then curves, and rank
    python tools/gaia_inject.py sample    # then check, and run: what the rules find

Begun 20 December 2026. [Packages](environments/gaia-windows.txt). It uses the tables of the northern sky that
`gaia_north.py` and `gaia_everyone.py` keep: stars north of −5 degrees, brighter than G 14.

## Why another search

The first ranked every star by how rarely its like fades as far. That does not find a star like Tabby's.
Of the 489 stars it calls oddest by fading, 451 are eclipsing pairs to Gaia: the rarest places are full of them.

So the known kinds are now set aside first, and the bar is fixed. A star is listed when:

- its faintest measurement is 10 times its usual scatter below its usual light or more, in G, blue and red alike,
  and 0.05 magnitudes or more in G;
- Gaia's images show a single star;
- it is not in VSX, the list of known variable stars, and Gaia gives it no kind of variation.

| | Stars |
|---|---|
| With enough measurements to judge | 2,479,160 |
| of them single | 1,598,684 |
| that faded so | 13,720 |
| and not in VSX | 3,834 |
| and of no kind Gaia names | **892** |

They are stars to look at, not discoveries. In 4,795 ordinary stars with nothing added, 0.8% pass the first rule.

## What each search finds

Made-up fades were put into the real measurements of 4,795 random northern stars, at their own times, and judged by both rules.
With nothing added, the stars' summaries come back as Gaia published them (medians and extremes to about 0.001 mag).

| Put in | A measurement falls in it | Found by the ranking, of those | Found by the new rule, of those | By the new rule, of all |
|---|---|---|---|---|
| A dip of 2 days, 0.2 mag | 4% | 2% | 74% | 4% |
| A dip of 10 days, 0.05 mag | 21% | 0% | 5% | 1% |
| A dip of 10 days, 0.1 mag | 21% | 0% | 54% | 12% |
| **A dip of 10 days, 0.2 mag** | 22% | 4% | **74%** | 20% |
| A dip of 10 days, 1 mag | 21% | 54% | 87% | 33% |
| A dip of 50 days, 0.2 mag | 74% | 4% | 76% | 61% |
| A dip of 200 days, 0.2 mag | 100% | 4% | 74% | 74% |
| 20 dips of 1 to 20 days, each up to 0.2 mag | 63% | 2% | 71% | 56% |
| A steady fade over all the years, 0.2 mag | 100% | 66% | 0% | 0% |
| A flare of 2 hours, 0.2 mag | 0.2% | 45% | 0% | 0% |

The dips are of fine dust, which dims blue more than red; grey ones are found nearly as often. "A measurement falls in it" means at half its depth or
more. "Of all" can be higher than the two before it multiplied, since a deep dip is found by its edges too.

- **Gaia's few visits are the first limit.** It passes a star about 86 times in the years it watched, in pairs, so four in five
  10-day dips go by unseen. No rule mends that; surveys that look every few nights (ASAS-SN, ZTF) or all the time (TESS) do.
- **Dips under 0.1 mag are mostly missed,** and Tabby's star has many of those.
- **The ranking is kept for steady fades,** which the new rule cannot see.

What the test leaves out: Gaia drops some measurements as faulty, and might drop a real short dip. A star with such dips might be given a kind by Gaia, or
be in VSX, and so be set aside. And a star in a close pair is left out whatever it does. So these shares are the most to be hoped for.

## First look: three hot stars that fade for months

`tools/gaia_fades_ground.py` asks ASAS-SN and ZTF about the stars that stayed faint for over a day in Gaia. Of the first eight, taken before all 892 had
arrived, three show long fades there too (20 December 2026):

| Star | G | Gaia's temperature | Fades, and how deep |
|---|---|---|---|
| **458026719880692096** (NGC 957 167) | 12.2 | 18,100 K | Faint from April 2015 at the latest, back by June 2016, 0.15 mag. **Fading again since about August 2026**, 0.13 to 0.17 mag by 18 December |
| 430961489551802752 | 12.9 | 16,600 K | July 2019 to May 2022, 0.14 mag |
| 511561739182662400 (LS I +62 175) | 12.2 | 22,400 K | July 2019 to February 2020, 0.08 mag; again in 2025, first seen faint in June and back by October |

ASAS-SN has the first star's present fading in all four cameras that see it, in two fields.

**The likeliest cause is a known one.** A fast-spinning hot star (a Be star) throws off a disc of gas now and then. Seen edge-on, the disc
dims the star by up to about 0.2 mag for months or years ([a model](https://arxiv.org/pdf/1712.02858), [Be stars in ground surveys](https://arxiv.org/pdf/1609.08449)).
It is not proved here. Such discs shine in a red line of hydrogen, and Gaia's averaged spectra (DR3) show that line dark in all three, as in an ordinary hot star. The disc may have been absent for most of them.
A spectrum of the first star while it is faint would tell.

None is in VSX. None is in the Be lists looked at either, though one Be search (J/A+A/638/A21) gives the second an 11% chance. Not every list was read, so they are not called new.

## Next

Every Gaia measurement of the 892 is being fetched. `rank` then says for each: how many fades, how long, how deep, how much deeper in blue than in red, and whether a second measurement within a day confirms
it. Those confirmed are looked up in ASAS-SN and ZTF, and checked against Gaia's signs of a false signal.
