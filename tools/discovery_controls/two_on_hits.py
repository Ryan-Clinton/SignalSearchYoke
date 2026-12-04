# A plain control: the production cadence test, with a candidate also needing hits in at least two ON looks
# (a track measured in a look without a hit no longer stands for a second). The rule the 2016 count points to
# (docs/method-originality.md): anything evolved has to beat this as well as the production test.
from onoff import judge as production_judge


def judge(looks):
    out = []
    for e in production_judge(looks):
        on_hits = sum(1 for p, m in enumerate(e["matches"]) if m is not None and looks[p].on)
        out.append(dict(e, label="unconfirmed") if e["label"] == "candidate" and on_hits < 2 else e)
    return out
