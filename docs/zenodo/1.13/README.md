# The Zenodo deposit of report 1.13

doi:10.5281/zenodo.24709150 (reserved; registered when the record is published).

Every file of the deposit is here except the evidence package,
`ssy-evidence-f988bf9.zip` (261,787,668 bytes), which is over GitHub's size
limit. Its SHA-256 is in `SHA256SUMS.txt`, and `ssy-evidence-f988bf9.manifest.json`
gives the SHA-256 and size of every record in it. The package can be made again
from this commit's data with `python tools/evidence.py build`, and checked and
reproduced as `REPRODUCING-RESULTS.md` says.

| File | What it is |
|---|---|
| `SignalSearchYoke-report-1.13.pdf` | The report |
| `ssy-evidence-f988bf9.zip` (in the deposit only) | The evidence package: every result record behind the report, built and reproduced at `f988bf9` |
| `ssy-evidence-f988bf9.manifest.json` | The package's manifest |
| `SignalSearchYoke-source-f988bf9.zip` | The source at `f988bf9` (`git archive`) |
| `REPRODUCING-RESULTS.md` | How to reproduce the results |
| `SHA256SUMS.txt` | The SHA-256 of each file above |
| `metadata.json` | The record's metadata as sent to Zenodo |
