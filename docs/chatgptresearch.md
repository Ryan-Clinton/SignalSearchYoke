# Deep research: What other SETI projects are doing — and what SignalSearchYoke could learn

Research reviewed through 8 November 2026 · Professional observatories, scientific search software and citizen-science projects

## The most important discovery

SignalSearchYoke is already tackling a genuine scientific problem, but the leading SETI projects do considerably more than search for a strong signal and check whether it disappears when the telescope points away.

The biggest differences are how they investigate suspicious detections, search for different kinds of transmissions, and measure what their software might be missing.

I've identified six projects particularly relevant to what you're building.

1\. SETI\@home — UC Berkeley

The original distributed SETI project operated from 1999 to 2020. It searched for narrowband transmissions, pulses and repeated patterns. Its final analysis reduced roughly 12 billion detections to approximately 100 signals warranting follow-up. Researchers began revisiting those locations with China's FAST radio telescope.

Best lesson: examine multiple signal types, preserve historical detections and search for recurrence over long periods.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://news.berkeley.edu\&sz=32)

Berkeley News+2



[A Mysterious Signal Looked Like a Sign of Alien Technology – Here’s What the Investigation Revealed](https://images.openai.com/static-rsc-4/Yk1ifqW7y1LJhvWfp-K0EueTCLeiViSKqfXvJCG3578TPlaD9IUzyJwQ4O8tArPBA3WdLS7MI3Odl9NtXB1VFSjkT_juvpU4P5yzaUGlCrwJOYdnbMXZcEVJ-mtJP8KhEOiE5aOyXg09o7RxxlsPCrhsq-eD0cf4C75gMWHRidY?purpose=inline)

2\. Breakthrough Listen / turboSETI

This is the closest comparison to SignalSearchYoke. It searches drifting narrowband radio signals and uses observation cadences, interference rejection and follow-up investigations.

Best lesson: rigorous candidate verification rather than simply collecting detections.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



[Classifying a signal | The Planetary Society](https://images.openai.com/static-rsc-4/wFeH7T8RoaT7kX2e9TAesBVuXsuML7m_0R8zbuYcKtt5sw1xBVF6784nJtyEcdZr1X-gGFfexG4OUQIl6MuPwuPN2J5djy6WcnS9KLINENWdtyqqccO_3e09rBdbbp_K11jop6tv17w5VbejysWYb4CD8oxvvzjxpx5a7cQG2Mg?purpose=inline)

3\. UCLA SETI — Are We Alone?

UCLA's search has examined observations of over 70,000 stars and planetary systems, reporting around 100 million candidate detections in a May 2026 paper. Approximately 99.5% are automatically classified as human interference; the remainder receives further inspection, including citizen-science classification.

Best lesson: classify and rank automatically, but keep a clear path for investigating unusual cases.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://arxiv.org\&sz=32)

arxiv.org+1



[The Very Large Array Radio Astronomy Observatory](https://images.openai.com/static-rsc-4/zLtBXtlYCPMFau91dyYlLs8l__VL4VlTuYZIeBqeBxdTbJrriFzRG0J6kTfmGVutyTflzEu9qnb1t6wMH5dNJ1sBgqyT9hN3VBgQsC02zCfvcJU1Cpyj48MTRiYmw5cT1Kfnnj4vuNhi5_aPuWHolbhAVCxxZnIvELQ-_SYy6dOUR9tximaVzt-Fv5KW4mHg?purpose=inline)

4\. COSMIC — Very Large Array

A modern search system operating alongside normal observations at the VLA. It processes signals in near-real time and uses multiple telescope beams and, in follow-up analysis, imaging to help establish where a signal originates.

Best lesson: independent spatial evidence is extremely valuable for ruling out interference.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.sciencedirect.com\&sz=32)

sciencedirect.com+1



[Detecting Voyager 1 with the ATA](https://images.openai.com/static-rsc-4/ujbrYSmrdOsUK_xjDtXIe5BZN0gOPIz-9tHEDfbj7IEqTyG9kXkDG4LspgV7cjb70KP2OT53i8tuPj3374aT_gziDQN9PoY343LFxglJGPCOONJdpvO_oWU7E_VqqwS-JgAIdf5sboS5LMYuyLAa8wufDEWCFZT8UEi6LCBB0Wo?purpose=inline)

5\. SonATA — Allen Telescope Array

An automated radio SETI system that maintains a history of interference, monitors several directions and can request immediate follow-up observations when something interesting appears.

Best lesson: an interference catalogue can become more useful as the project accumulates experience.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://doi.org\&sz=32)

doi.org



[SciPy Conference 2022 – GPU Accelerated TurboSETI Poster](https://images.openai.com/static-rsc-4/c0K1mtWHOzDuVrIPcy53BX6W7z7oSfTU1-j4Kv0OOMh4b4eZpi4qE0hHVvc5-hPBfJ4cOTlkLaCPhWqH7n4p4rH1L_8nDVzwqi_7wDWdikglAdIC8hUSr2LGZnXyuQ6FTu7jLHOjlZ6KaiqEImRk9eo4MUacV_22HFwHzZ-cg_4?purpose=inline)

6\. Hyperseti — GPU-accelerated SETI

A GPU-oriented search pipeline developed within Breakthrough Listen. It implements frequency-drift searches, spectral preprocessing, signal detection and tools for inspecting results.

Best lesson: use the GPU for the expensive signal processing, while retaining traceable measurements and scientific validation.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://hyperseti.readthedocs.io\&sz=32)

hyperseti 0.5.2 documentation



## 2. The biggest scientific lesson: detecting a signal is the easy part

One particularly relevant case is BLC1.

[The Radio Signal From Proxima Centauri Came From Earth After All - Universe Today](https://images.openai.com/static-rsc-4/_evXjwsYVyDp7u0KZcke1UimKgiqhmzCOTfrki-qJBESeHu9ftHfLdQrh4wGbJ91LXJAyAJDLm-15_irzh0mjKLqqYJvkqIxI8cFbNwyOEj15cm9Zy2sdMrq_hwHpb46AwbVkjRGZZe0Jf8rgtOxSIFWi4fTQ22foSBeePoNfDM?purpose=inline)

[Analysis of the Breakthrough Listen signal of interest blc1 with a technosignature verification framework | Nature Astronomy](https://images.openai.com/static-rsc-4/PbBVl3KJ5XKY3hfpLtRtJnfNmxN-to2ujtA1_vQ9bqpNZxwxlyY7K3ZW9qax81BYXzn8atU2jtQ4W_2K1HzFyC_R3Llo857nI6lk8r7hjFNLNFq98phJlJSh9VfV8qtPKsZWK1oTn3CqTtNd8UgNdbvDVD0knDLBd9TCJEcc6-s?purpose=inline)

[Search for ET underway with CSIRO’s Parkes radio telescope - CSIRO](https://images.openai.com/static-rsc-4/1UZvcTDXfzdZ3G786v1Uoh2WZUPBxzdloBv-jY9-jXK5gWDjyyxD8t4dC9b3tothq81Q1J0Thx3cyJzCXGJLQJbwGOHIksarnN5iBWnheLL0RvIoiiC1w1D-bM5OKzMb6Db4dMsU_kQQnjjYDeNGI3a3TffF_Cd2Zt72XNPcxNU?purpose=inline)

5

In 2019, observations towards Proxima Centauri revealed a narrowband signal near 982 MHz. It lasted for hours and had several features expected from an interesting transmitter.

It was exciting enough to trigger months of detailed investigation.

The eventual conclusion was human-made interference.

The decisive evidence came partly from discovering related signals elsewhere in the observations. The suspicious signal had characteristics that conventional ON/OFF screening had not adequately explained.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://seti.berkeley.edu\&sz=32)

Breakthrough Listen's First "Signal of Interest"+1



This matters because SignalSearchYoke's current candidate checker is quite basic. It mainly asks whether a frequency belongs to a commonly used communications band and whether the signal has zero drift.

Those checks are worthwhile, but they're nowhere near the thoroughness of the BLC1 investigation.

A stronger candidate investigation system would examine whether a suspicious frequency, drift pattern or related signal occurs in other recordings, other directions or other observing sessions.

The scientific aim should be to eliminate plausible interference explanations, not merely to label an unusual signal as unexplained.

## 3. Signal types other projects search for

SignalSearchYoke currently concentrates on continuous, narrowband, drifting radio signals. That is a well-established SETI target, but not the entire search space.

Continuous narrowband tones

Already in SignalSearchYoke

A concentrated signal that persists while gradually changing frequency. This is the classic type searched by turboSETI and many Breakthrough Listen surveys.

[The Search for Extraterrestrial Intelligence (SETI) – Astrobiology](https://images.openai.com/static-rsc-4/_fWR6my4S-QP5tgMy-NTofA5oTiyq26IzyFfmgORR5iNSE2qRG4GqkcMIlTb1ug3Sf0e3njn4MlYoGljyYJToHoitklwFVVZSTc7dbnEeaQd26FMVgaoUs9rG1GaafnycFgS8pHeI41DcPQeuKtaC6q64GsEu3Udr_UdUd_gGjs?purpose=inline)

Periodic pulses

Not currently implemented

A transmitter that sends brief bursts at regular intervals rather than broadcasting continuously.

SETI\@home searched for pulse patterns. The newer BLIPSS specifically uses a fast-folding algorithm to find repeating signals.

[image](https://www.google.com/s2/favicons?domain=https://setiathome.berkeley.edu\&sz=32)

setiathome.berkeley.edu+1

[FAST uncovers emission properties of three long-period pulsars](https://images.openai.com/static-rsc-4/TRfevNEd6soV7cVXkCl_jAY3nmb9oYvVpistXzw96rA9hpY95EZULb_GS22whDz47jwHONG4iEk-W1qAc_6cCBC2t9IrWUDB2fRKKaDsE8ZeVWMTQ_tEJExY0KWvdLg6Oek1brtm4-y1rFndNl1g3j07v1Y6IoxzxjOc02UC8l0?purpose=inline)

Signals with unusually fast frequency drift

Only a limited range currently searched

SignalSearchYoke searches up to ±4 Hz/s. Some professional searches go substantially further; a 2026 COSMIC study reports examining drift rates up to ±50 Hz/s.

Expanding the range requires care because signals can smear across frequency channels during each recorded spectrum.

[image](https://www.google.com/s2/favicons?domain=https://arxiv.org\&sz=32)

arxiv.org+1

[Detecting Wow! Signal | Kaggle](https://images.openai.com/static-rsc-4/DD9DBShgL1jK0XGfRxum-w4YR6mor1K4zRkr6luQuUoPdozHoGvkNPZnfKsl3pcS_J_Ku3Vhe7W-MdG_HCuPOCoa4bUXvUpxzSzutdvbjPcRpJov741tARBAhXg-fkkTR4S9N5DkvRs7dmrml6mbaDkRq3zl7kEdoTOywpELGW0?purpose=inline)

Non-standard and intermittent signals

Limited current coverage

A signal might be visible in only one observing period, repeat after hours, vary unpredictably, or look unlike a simple straight line.

Research groups have used machine learning and alternative signal-processing techniques to investigate patterns traditional narrowband searches might miss.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.nature.com\&sz=32)

nature.com+1



[中央研究院-【專欄】 探索轉瞬即逝的神秘宇宙電波脈衝來源——臺灣宇宙電波爆廣角監測實驗 （BURSTT）](https://images.openai.com/static-rsc-4/w4sc-Gu0g35tBCPaqvutq8iktM5d5FjVTC-gbw1sMHkGogDYWrgRbFqm7CUlw7nHs795M2zcJX2yT1o8UyFxd3M733hRjEXAlEO7EHeHBNjkvMRVcbYPKkkL99p39SudpuwHEorj-qz6wPlZd5WwEjw5NHA6SRrfHc2VSKSifIc?purpose=inline)

There's an important limitation: not every search can be applied effectively to every existing data product. For example, looking for very short pulses may require higher time-resolution observations than SignalSearchYoke currently reads.

The project should first establish which additional signal types its available recordings can actually support.

## 4. What other pipelines have that SignalSearchYoke lacks

This is the most useful comparison for development.

| Capability                            | SignalSearchYoke now                   | Other projects                                 |
| ------------------------------------- | -------------------------------------- | ---------------------------------------------- |
| Narrowband drift search               | Yes                                    | turboSETI, Hyperseti, COSMIC                   |
| ON/OFF filtering                      | Yes                                    | Standard professional practice                 |
| Synthetic signal recovery             | Yes, single-look measurements          | SETI\@home, setigen and others                 |
| Detector comparison                   | Yes, against turboSETI                 | Independent pipelines and published benchmarks |
| Full-frequency coverage               | Incremental; 12/308 blocks             | Large-scale archival or continuous surveys     |
| Cross-session RFI catalogue           | Not yet                                | SonATA and broader survey pipelines            |
| Automatic signal visualisation        | Not a developed investigation workflow | Hyperseti and UCLA citizen science             |
| Multiple signal morphologies          | Limited                                | SETI\@home, BLIPSS                             |
| GPU detection                         | Not yet                                | Hyperseti, modern telescope backends           |
| Independent follow-up                 | Not yet                                | SETI observatories and research teams          |
| Well-characterised search sensitivity | Preliminary injection tests            | Published large-scale sensitivity studies      |

Three differences stand out.

### A. Build an interference history, not just a frequency blacklist

SonATA's approach is particularly interesting.

It maintains information about radio interference detected over time, rather than treating every observation independently. When a suspicious signal appears, it can compare its characteristics with previously observed interference.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://doi.org\&sz=32)

doi.org



SignalSearchYoke already keeps sweep results, but doesn't yet systematically use old observations to learn which signals repeatedly appear regardless of the target.

Imagine the software searching Tabby's Star today, another star tomorrow, and eventually noticing that a similar signal appears repeatedly at the same frequency across unrelated sky positions.

That's strong evidence of interference.

Conversely, repeated detections associated with one direction deserve closer scrutiny.

This could be one of the most valuable improvements to the existing candidate checker.

### B. Generate a proper visual investigation report

Professional pipelines make extensive use of waterfall plots: time on one axis, frequency on the other, and signal strength represented by colour.

[SETI Breakthrough Listen - E.T. Signal Search | Kaggle](https://images.openai.com/static-rsc-4/ue-RpgFF8WvOLAp8YkEXVBYzc_FIfK1VJZFVWQ75SlT_26llsSToVRRdGrc-FnW6z91d4oXZ3fClMRFiNUyqaftYlknO-krI-iUyAsNx7rbvO1V26elc1K62n86Zh33heM3gcplCGcGiwAwopswlUGYEZo6sR7iuMAm2TSGi1ec?purpose=inline)

[kaggle.com](https://www.kaggle.com/c/seti-breakthrough-listen?utm_source=chatgpt.com)

A SignalSearchYoke result should ideally let you inspect all six observations together.

It could display the candidate's track, its measured frequency and drift, the corresponding OFF observations, nearby competing detections and the interference evidence.

This is more useful than simply reporting that the signal passed or failed a threshold.

Hyperseti provides hit-browsing and visualisation tools, while UCLA's citizen-science project relies on human inspection of interesting signal patterns.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://hyperseti.readthedocs.io\&sz=32)

hyperseti 0.5.2 documentation+1



### C. Improve synthetic testing before expanding the search

SignalSearchYoke has already done something important: injected artificial drifting tones into genuine radio noise and measured detection recovery.

But professional studies go further.

For example, SETI\@home's final analysis used artificial signals that represented persistent extraterrestrial transmitters across a range of powers, bandwidths and planetary-motion parameters. Those synthetic signals helped validate its rejection and ranking algorithms.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://arxiv.org\&sz=32)

arxiv.org



This is significant because a detector could appear excellent at finding injected signals, then have its subsequent interference filters discard the very signals it was designed to find.

For SignalSearchYoke, the most meaningful future measurement would be:

Of the artificial transmissions introduced into a complete set of observations, how many survive the entire search and candidate-investigation process?

That is more informative than measuring individual detections alone.

## 5. GPU acceleration — what the professional projects have learned

Your preference to run this on the desktop with its GPU makes sense, but there's an important lesson in Hyperseti's documentation.

The project uses GPU kernels to calculate frequency-drift searches efficiently. Its developers also point out that once the search calculation becomes fast enough, data access and finding individual hits can become bigger bottlenecks.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://hyperseti.readthedocs.io\&sz=32)

hyperseti 0.5.2 documentation



That is directly relevant to SignalSearchYoke, which reads slices of large HDF5 files over the internet.

Right now, the repository records a complete six-observation slice requiring about 880 MB of network transfer and 23 minutes of processing and downloading.

For the 308-block Tabby's Star cadence, simply multiplying that observed duration suggests roughly 118 hours of work. That is an illustrative estimate, not a benchmark for the entire sweep.

I would therefore have PowerShell Claude measure these separately:

- Network transfer and HDF5 decompression.
- CPU preprocessing and normalisation.
- Drift searching and candidate detection.
- GPU transfer and computation, if GPU acceleration is introduced.

That identifies where hardware acceleration will actually help.

Two particularly worthwhile existing implementations to examine are [Hyperseti](https://hyperseti.readthedocs.io/en/latest/?utm_source=chatgpt.com) and [setigen](https://github.com/bbrzycki/setigen?utm_source=chatgpt.com), the latter for generating realistic synthetic radio signals.

There is no need to rewrite the detector before comparing those approaches.

## 6. What should SignalSearchYoke investigate next?

I've ranked the opportunities by their potential scientific value for your project, rather than by how impressive they sound.

Cross-target interference intelligence

Highest priority

Build a history of detections across targets, frequencies and observing sessions. Use it to identify signals recurring across unrelated directions.

This strengthens the evidence behind future candidate classifications.

A proper candidate investigation report

Produce six-observation waterfall comparisons and retain relevant signal measurements, original recording references and the reasons for each classification.

A candidate should be something a human could genuinely investigate, not just a line in JSON.

Whole-pipeline synthetic signal recovery

Test whether artificial signals survive detection, ON/OFF analysis and interference rejection, including realistic drift patterns and intermittent transmissions.

Benchmark a professional GPU detector

Compare the existing CPU algorithm with Hyperseti or another suitable GPU implementation, preserving the same observation data and detection criteria.

Periodic signal searching

Investigate BLIPSS and the signal types that fall outside SignalSearchYoke's current narrowband continuous-tone approach.

Expand beyond Tabby's Star

Broaden the target selection once the current pipeline is dependable. Nearby exoplanet hosts, unusual stellar systems and published SETI targets would all be reasonable candidates.

## 7. A particularly interesting opportunity: independent re-analysis

One of the most important findings from SETI research is that the same observations can yield different candidate lists depending on the algorithms used.

In 2023, a deep-learning analysis of Breakthrough Listen observations of 820 stars identified eight interesting signals that previous processing had not highlighted. Follow-up observations did not detect them again, so they were not established as technosignatures.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.nature.com\&sz=32)

nature.com+1



A larger 2025 archival search studied 4,477 hours of Green Bank data across thousands of pointings. This demonstrates how much research value can remain in previously collected observations when different methods are applied.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://doi.org\&sz=32)

doi.org



That's precisely where SignalSearchYoke could be useful.

You don't need to operate a radio telescope or discover a completely new dataset. You can independently analyse existing observations using different algorithms, then compare what your search finds with published work.

A meaningful result doesn't have to be extraterrestrial intelligence. Discovering that a particular search method systematically misses weak drifting signals, or falsely classifies certain interference, is valuable technical research in its own right.

## 8. My proposed direction for SignalSearchYoke

I wouldn't make the project a clone of SETI\@home. Nor would I immediately add AI models, dashboards, distributed computing, dozens of signal types and an elaborate automation system.

Its biggest existing advantage is that it is small enough to understand, inspect and experiment with.

The most compelling direction is:

An independent, GPU-capable SETI research system that systematically searches public radio observations, investigates unusual signals and builds an increasingly useful record of radio interference.

That's ambitious enough without making it bloated.

The immediate scientific priorities should be better candidate investigation and reliable measurement of detection sensitivity. Wider frequency coverage, more stars and new signal types then become worthwhile extensions rather than just more processing.

The current new repository has searched 12 of Tabby's Star's 308 frequency blocks, and has not reported a candidate. I would preserve that work, but wouldn't treat completing all 308 blocks as the only objective.

There is a more interesting question for PowerShell Claude to answer first:

Can SignalSearchYoke find something that professional pipelines missed, and can it demonstrate convincingly why the finding deserves attention?

That is a real, testable research goal.

### Key technical references

- [SETI@home: Data Analysis and Findings (2025)](https://arxiv.org/abs/2506.14737?utm_source=chatgpt.com)
- [BLC1 technosignature verification framework](https://www.nature.com/articles/s41550-021-01508-8?utm_source=chatgpt.com)
- [Hyperseti technical documentation](https://hyperseti.readthedocs.io/en/latest/?utm_source=chatgpt.com)
- [BLIPSS periodic signal search](https://github.com/UCBerkeleySETI/blipss?utm_source=chatgpt.com)
- [UCLA SETI candidate-classification project](https://www.zooniverse.org/projects/ucla-seti-group/are-we-alone-in-the-universe/about/faq?utm_source=chatgpt.com)
- [Breakthrough Listen machine-learning search](https://seti.berkeley.edu/ml_gbt/?utm_source=chatgpt.com)