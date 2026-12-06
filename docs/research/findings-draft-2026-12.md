# Findings since the last published report, draft (December 2026)

A draft for the next version of the public report. Nothing here is published until Ryan says so. Each finding
names the record it rests on.

## 1. A research engine that tests hypotheses about signals nobody has looked for

The project now proposes and tests hypotheses about kinds of signal the conventional search would miss, through
common's research engine. For each hypothesis:
- a signal generator plants the signal in real data;
- a detector looks for it;
- the project's own pipeline (search and cadence test) is the baseline.

A hypothesis shows a gap where its detector finds what the pipeline does not, at a false rate set on control
arrangements of the same data.

Before it was trusted, the new engine was checked against the project's first engine on 60 real blocks: every
measurement compared was the same ([research-engine-migration.md](research-engine-migration.md), "the full
comparison"). That covered detector scores (to one part in a billion), pipeline candidate counts at five cuts,
the plantings, and what was found.

## 2. A blind spot of the processing, and a rule against exploiting it

The production search ignores about 420 channels at each end of every slice (421 on KIC 8462852, 409 on HIP
17147): a drifting line starting there would run off the slice. One hand-made hypothesis, a tone planted
80-220 channels from an end, showed a gap at every strength from 19 up. That gap was the blind spot, not a
better detector. The engine now refuses any planting there, and tells proposers why. The rule is about place,
not kind: a signal of a shape the search was not built for still counts anywhere else.

## 3. Control arrangements must look like a real search

The false rate is set on wrong choices of ON looks. A choice that sets the session's first half against its
second scored far above everything else on two crowded HIP 17147 blocks (116 and 71, against under 1 on the
true cadence). No search in the true cadence meets that contrast. The controls are now only choices where each
ON look sits next to its OFF look in time, as in the real cadence: four of the seven such.

They were chosen after these results were seen. So they were checked on 20 further blocks of each class that
played no part in choosing them ([research-engine-migration.md](research-engine-migration.md), "the new
controls on fresh blocks").

## 4. Where controls run hotter than the truth

On three of the first ten clean KIC 8462852 blocks the band's shape changes through the session, unevenly
across frequency. A band-power detector then scores 10-36 on the controls and 4.5-9 on the true cadence,
because the true cadence's interleaving cancels the change and the controls' does not. None of the twenty fresh
clean blocks shows it.

A per-channel trend correction was tested on 30 blocks and rejected. It did not cool the controls, it made the
true cadence alarm on those blocks, and it cost some recovery of real signals. The change sits on the same
channel scales as the signals, so only the cadence can separate them.

## 5. The hand-made hypotheses

| Hypothesis | Result |
|---|---|
| tone at a slice end | refused: the blind spot (2) |
| flat-topped band in the ON looks | clean gap at strengths 19, 75, 300 on 20 fresh blocks, false rate not shown (insufficient); stopped on the first ten by a failed false rate (4); no gap on crowded blocks. Awaits an independent version |
| textbook drifting tone | no gap: the pipeline finds it from strength 19, as it should |
| noise only | no gap, as it should |

## 6. Limits

- Ten or twenty blocks a class is screening, not proof. A false rate of 0.1 a run needs 30 held-out runs with
  none over to show. The runs come from the same blocks, so they are correlated.
- The engine counts the false rate per run (one control arrangement standing for one search of one block).
  Counting per block, as the first engine did, would be stricter four times over.
- No model-proposed hypothesis has been tested yet. The first batch of six is ready, and runs when spare
  credits allow.
