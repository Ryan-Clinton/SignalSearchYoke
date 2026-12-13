# The proposers' viewpoints: a library with its sources

Written 13 December 2026. The research engine asks a model for each new hypothesis with one viewpoint to
think from and one conventional assumption to drop (`research_domain.VIEWPOINTS`, `ASSUMPTIONS`; a cell takes
entry `cell % count` of each). They are kept in [`config/research_library.json`](../../config/research_library.json),
each with its source and how firm that is (a measured result, a published proposal, speculation or fiction),
and beside them the ideas this data or engine cannot test, with what testing them would need. An idea is
recorded there rather than left out because the engine cannot reach it: the engine's reach is a limit of this
project, not of what a sender might do.

The aim is the project's: to widen what the proposers think of, not to steer them to an answer. So an entry
is a way of looking, never a signal shape or a detector, and a new one is added only when the lists do not
already cover it. Entries are only appended: a cell's plan is fixed when it is first asked for, so cells already
run, and the corrected-controls re-test, keep the viewpoint and assumption they had.

## What was read, and what it holds

Checked against the original papers, the publishers' pages, arXiv or Crossref on 13 December 2026. The two
ScienceDirect abstracts (Vakoch 1998, Doyle et al. 2011) could not be read, since the publisher asks for a
CAPTCHA: their citations were confirmed through Crossref and Semantic Scholar, and their content is from the
authors' wider published programme.

| Source | What it establishes | Standing | In these spectra (2.79 Hz, 18.25 s, total power) |
|---|---|---|---|
| Sharma et al. 2024, *Nature Communications* 15, [doi:10.1038/s41467-024-47221-8](https://doi.org/10.1038/s41467-024-47221-8) (Project CETI) | 8,719 sperm whale codas vary in rhythm and tempo (not depending on context) and in rubato (gradual change of length across neighbouring codas) and ornamentation (an added click), which combine freely | measured; the meanings are unknown | gradual change between neighbouring units, or an add-on to one, can show across the 16 spectra of a look or across looks; click timing cannot |
| Doyle, McCowan, Johnston & Hanser 2011, *Acta Astronautica* 68, 406, [doi:10.1016/j.actaastro.2009.11.018](https://doi.org/10.1016/j.actaastro.2009.11.018) | Zipf slope and higher-order entropies measure structure in animal repertoires (dolphins near −1); proposes them as a filter on a received signal | measures established; use for SETI a proposal | needs a stream of symbols, which 16 spectra a look barely give; already within "information theory" |
| Vakoch 1998, *Acta Astronautica* 42, 697, [doi:10.1016/S0094-5765(98)00029-0](https://doi.org/10.1016/S0094-5765(98)00029-0) | designing messages from icons and indexes before arbitrary symbols | proposal; about writing messages, not finding them | none |
| Matessa, Vakoch et al. 2022, *Acta Astronautica* 192, 77, [doi:10.1016/j.actaastro.2021.11.029](https://doi.org/10.1016/j.actaastro.2021.11.029) | decoding after detection: the message's dimensions, its symbols (delimiters, values, relations), meanings from ratios of physical quantities | proposal | spacings in physical ratios could show; within "the history of SETI" |
| Vakoch (ed.) 2014, *Archaeology, Anthropology, and Interstellar Communication*, NASA SP-2013-4413 | reading signs without shared context, by analogy with archaeology and undeciphered scripts | essays | a way of looking, with no method: added as a viewpoint |
| Luo, Cao & Barzilay 2019, ACL, [doi:10.18653/v1/P19-1303](https://doi.org/10.18653/v1/P19-1303) | decipherment of Ugaritic and Linear B, given a known related language | measured | decipherment, not detection, and needs a related language: none |
| Messerschmitt 2012, *Acta Astronautica* 81, 227, [arXiv:1111.0547](https://arxiv.org/abs/1111.0547) | a signal made resistant to interference and fully sensitive to noise looks like white noise and is found by a matched filter; an energy detector loses about 10 dB for each tenfold rise in time-bandwidth product | proposal | only its faint total power shows; already tested here (seed_flat_band, x0003_new, x0004_new) |
| A Sign in Space (SETI Institute, ESA ExoMars TGO, 24 May 2023) | the message travelled as ordinary telemetry, BPSK subcarriers either side of a carrier; its decoding took until June 2024 | an exercise; the cellular-automaton reading is the artist's answer, not science | the shape (carrier and symmetric sidebands) shows in power spectra; the content needs voltages |

No published SETI work on deliberate absences (notches, gaps) as a signal was found; that assumption is marked
as speculation. Structure inside spectra has fooled searches before: Borra's periodic spectral modulation was
traced to absorption-line spacing (Hippke 2019), which is why every new idea goes through the engine's controls.

## The fiction, against what the lists already hold

| Work | Its idea | Where it sits |
|---|---|---|
| Chiang, *Story of Your Life* (1998); *Arrival* (2016) | a message written whole; physics from the end of a path | the linguistics and variational-physics viewpoints and the time-order assumption (3baa7c5) |
| *Arrival*: twelve ships, each given part | a message only whole across places | within one block, "each event stands alone"; across stars, not testable here (below) |
| Lem, *His Master's Voice* (1968) | structure found without knowing purpose; the observer's own patterns | the archaeology viewpoint; the controls |
| Lem, *Solaris* (1961); Watts, *Blindsight* (2006) | intelligence that does things without communicating | "communication is the purpose" |
| Miéville, *Embassytown* (2011) | meaning in two voices at once | "each event stands alone"; tested already as x0019_new, a codeword sent twice at a fixed frequency offset |
| Sagan, *Contact* (1985) | a message in layers | the single-scale assumption |
| Chiang, *The Great Silence* (2015) | evidence overlooked because it was filed as uninteresting | "it sits where the processing looks", and the engine's questions about the unexplained one-look events |

## Added, folded in, and not taken

Added on 13 December 2026 (16 viewpoints, 12 assumptions):

- **Animal communication research**, from Sharma et al. 2024 and Doyle et al. 2011: combinatorial structure
  measured (rhythm, tempo, gradual change and add-ons between neighbouring units) while its meaning, if any, is
  unknown. The words the proposers get say so, so they do not start from a stronger claim than was measured.
  Not covered before.
- **Archaeology and anthropology**, from Vakoch 2014 and Lem: recognising a made thing without the maker's
  context. Covers semiotics.
- **Mathematics of invariants**: structure that keeps its identity through stretching, shifting, scaling or
  reordering. Speculation.
- Assumptions: **it adds power rather than taking it away**; **its structure shows at a single scale**;
  **its structure is regular or repeats**.

Folded in, as the lists already cover them: complex systems (statistical mechanics), coding theory (information
theory, telecommunications), evolutionary cognition (evolutionary biology), distributed sources (each event
stands alone), music theory (animal communication), a noise-like signal (narrowband; telecommunications),
no conscious sender (communication is the purpose). Not taken: computational decipherment and the decoding
literature, which come after a detection; cellular automata, which would prescribe a generator; perceptual
psychology, which is the controls' job rather than a viewpoint; the observer setting a message's bounds, a
continuous alphabet, several readings at once, which gave no change a proposer could act on.

## What this data and engine cannot test yet

Kept in the library's `not_testable_here`, with what each would need. They are open questions, and the
openings for the project's next capabilities, not ideas ruled out:

| Idea | Needs |
|---|---|
| a message across several stars or transmitters | hypotheses over several blocks of different targets; the engine gives one block, one star and one 2.9 MHz slice, at a time |
| a message across more than one coarse channel | blocks of several coarse channels of the same looks |
| timing finer than 18.25 s | the 2.86 kHz, 1.07 s product or the 366 kHz, 349 µs product ([sensitivity-and-prior-searches.md](sensitivity-and-prior-searches.md)) |
| a noise-like waveform found by a matched filter; content in phase or modulation | voltage data, public for few targets |
| information in polarisation | full-Stokes data |

The first two are changes to the engine's unit of work, the third and the rest to what it reads; none is
planned yet. They are weighed in [next-work.md](../next-work.md) beside the project's other next steps.

## The rotation

A cell takes viewpoint `cell % V` and assumption `cell % A`. That reaches only lcm(V, A) of the V × A pairs:
all 117 with the earlier 13 and 9, which share no factor, but 48 of 192 with 16 and 12. The fix belongs in
common's engine, so that no project's list lengths limit its pairs: assumption `(cell + cell // lcm(V, A)) % A`
reaches every pair within V × A cells and is the same as now for every cell below lcm(V, A), so no cell number
already in use maps differently. It was sent to common's session on 13 December 2026 and landed on common's main in ebc63e4 (`engine.assumption_index`, with a test of the coverage); this project picks it up
when it moves from its pinned engine to common's main after the re-test. The first 48 cells repeat no pair
either way.
