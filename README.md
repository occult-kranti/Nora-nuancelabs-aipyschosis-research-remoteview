# Blind Image Lab

An offline simulator and research toolkit for the Emma and Nora remote-viewing claims. The package includes a public-source case study, experimental methods, an interactive simulator, and a separate workflow for real observations.

**Live study status · 29 December 2026** — 200 matched targets planned, 400 replies required, **0 delivered**. The guest session reached a microphone block before prompt delivery. No measured hit rate or comparison between the personas exists. The simulation scripts have no connection to either product.

## Training on archived remote-viewing reports

[Study and results](field/README.md) · [Download the offline viewer](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/raw/refs/heads/main/field/Remote-Viewing-Lab.html) · [All comparisons](field/run/) · [Reproduce training](field/reproduction.md) · [Papers](field/methods.md) · [Software review](field/tools.md)

We used 230 published session sections across 70 projects. A model trained on 100 reports tried to match descriptions from the same project. Its BGE layer memorized even scrambled labels and lost 11 matches on held-out projects. Retaining more sensory words helped in two exploratory checks. This tests archive matching. The separate hidden-label run below uses synthetic scenes.

## Synthetic replication and training-data review

[Read the findings](replication/README.md) · [Download the interactive results](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/raw/refs/heads/main/replication/Scene-Replication.html) · [All 200 blind decisions](replication/run/blind-results.csv) · [Methods and papers](replication/literature.md) · [Run or verify locally](replication/reproduction.md)

Qwen3.5-2B scored **50/200** on fresh hidden labels. Always choosing A would have scored 49. The adjusted test did not establish accuracy above chance. On supplied clues, changing 100 short training phrases to 100 richer sentences moved BGE from 28/40 to 29/40. A separate experiment found a tradeoff between avoiding explicitly excluded scenes and preserving clean answers. All runs used synthetic text and free local inference.

## Earlier two-model experiment

**200 concealed scene labels, two real open models, no Nuance observations.** After training a small classifier on each frozen model, FLAN-T5 got 48/200 blind choices right and SmolLM2 got 35/200. Neither reliably exceeded the 20% chance baseline. Accurate verbal clues raised scores to 154 and 173. Misleading clues reduced them to 10 and 3.

[Read the analysis](models/README.md) · [Interactive offline viewer](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/raw/refs/heads/main/models/Five-Hidden-Scenes.html) · [Every hit and miss](models/run/outcomes.csv) · [Training data and reproduction](models/reproduction.md)

## New research and voice tools

- [Who built Emma and Nora and what the public code contains](research/nuance-code.md) traces the developer repository, model descriptions, performer interviews and claims about unseen information. [Monroe, Gateway and Tesla](research/monroe-tesla.md) checks the reported probabilities and identifies possible information channels.
- [Windows virtual microphone and voice](voice/README.md) explains the offline Piper voice, VB-CABLE endpoints and private playback log. [Transport tests](voice/preflight.md) distinguish local sound, a virtual microphone and actual provider delivery. [Windows fallback](voice/windows.md) sends a single operator WAV to an explicitly selected cable. No interface uses paid model or speech credits.
- The [local two-model protocol](models/protocol.md) fixes a separate five-scene identification task. It uses independent open models. Its observations never enter the Emma or Nora trial register.

## Open the program

[Download the single HTML app](https://github.com/occult-kranti/Nora-nuancelabs-aipyschosis-research-remoteview/raw/refs/heads/main/Blind-Image-Lab.html). Save the file and open it in a modern browser. GitHub’s file preview displays source. The downloaded app runs without a server, subscription, API credentials or network connection.

1. Choose **Simulator** and **Run 200 paired trials**. The default is a reproducible null example. Try the deliberate clue condition, always picking the first slot and perfect access. These are software controls.
2. Explore colors, concrete words, random three-digit numbers, repeated triples, food, trees, architecture, detailed landscapes, movement and a marked coordinate grid. Shuffle practice examples and toggle the random code. The motion gallery exports a looping GIF and a silent WebM when supported.
3. Open the results table to filter all hits or misses by script, instruction, code and category. **View** shows the target and selection. CSV and JSON exports cover all 400 rows regardless of the active filter.
4. Before any real study read the [protocol](research/protocol.md). Use **Custody** on an independent offline device. Only the operator file goes to the person running the sessions. Give the judge only the masked ballot after reply lock. A second tab on the same device cannot enforce independence.

## Motion example

![Animated steam train practice card](examples/practice-train.gif)

[Silent WebM example](examples/practice-train.webm) · [Export script](lab/export_motion.py). Both files show the same unassigned practice stimulus. The GIF encodes 24 frames at 100 ms each. Live video capture timing varies by browser.

## Results from software checks

| Control | Observed hit rate | Expected | Interpretation |
|---|---:|---:|---|
| Independent scripted guesses | 20.06% | 20% | 1,000 mixed simulations with 400 answers each |
| Select first slot | 20.14% | 20% | Check for systematic ordering |
| Use task ID modulo five | 19.91% | 20% | Check a simple code-based prediction |
| Reveal to script A on 30% of analytical prompts | 44.12% | 44% | A’s analytical group only, 100,000 simulated replies |

The primary null run with seed 20261229 had [84 simulated hits and 316 misses](lab/simulation-only.csv). The full audit and sensitivity runs are in [benchmark.json](lab/benchmark.json). Under independent scripted guessing 44 of 1,000 complete null experiments triggered at least one of four Holm-corrected cell screens. No row comes from a Nuance conversation.

## Read the research

| Question | Material |
|---|---|
| What was in the actual recordings? | [Three-page working paper](research/archival/Who-Named-the-Event.pdf) · [Source map](research/archival/audit.md) · [37 coded contributions](research/archival/episodes.csv) |
| What did Nuance claim and where is the controversy? | [Initial six-page research brief](legacy/Emma-Nora-and-Remote-Viewing.pdf), including other products, five community threads, privacy, performance and allegations. Its one-person statistical example is superseded. |
| Which studies and books inform the design? | [Experimental evidence and critiques](research/experiments.md) · [Books, manuals and historical exchanges](research/books.md) |
| Can agreement be confused with a health outcome? | [Clinical and language evidence](research/psychosis.md). The repository name is a search label. No participant diagnosis is inferred. |
| How would an actual session be scored? | [Prospective mixed study](research/protocol.md) · [Power, multiplicity and missingness](research/quantitative.md) · [Earlier photo register](legacy/Trial-register.csv) |
| How do I assess research quality? | [Ten revision rounds](review/rounds.md) · [ICWSM and ACL ARR checklist mapping](research/review-standards.md) |
| How do I use offline photographs? | [Separate Python workflow](study/README.md) · [CC0 source manifest and reconstruction](study/custody/SOURCES.md) · [New illustration generator](study/scenes.md) |

The most specific independently checkable finding concerns who said what first. Nora mentioned a siren before the caller described a collision. The caller supplied the collision. A later reaction concerned a fountain. The written repost omitted the intervening exchange. Emma’s dog example included caller-supplied cues. For timestamps, uncertainty and a stricter alternative correspondence rule see the source map.

## Reproduction

The HTML is self-contained. Rebuild or verify the software from this repository with Python 3.11+ and Node 20+.

```sh
python lab/build.py
python lab/package_offline.py /path/to/distribution
python voice/package_windows.py /path/to/distribution
python research/archival/audit.py
cd lab
node smoke.js
```

The optional browser integration test uses Python Playwright and installed Chromium. Set BROWSER_BIN to the executable path if needed. Run `python lab/browser_test.py` from the root. Set LAB_FILE to test an alternate built file. Rebuild the linked working paper with Pandoc, Playwright and Chromium using `python research/archival/render.py`. For extra statistical cross-checks see [study instructions](study/README.md). The software is a research prototype. The working paper has not been independently reviewed, submitted, preregistered or accepted.

## Public release boundary

Commitment digests allow later checking against records kept independently. They do not authenticate a browser interaction. Access to the private key permits early decryption. Keep live study files, keys, identifiable material and permitted recording evidence out of shared storage. The archived sample vault has no observations and must not be used in a live run. The public photo archive is distributed through pinned source records and a verified reconstruction script. No private source transcripts or recordings are redistributed.

The study scripts make no service calls. A manual session requires a working microphone, permission to collect the intended data, and a supported free connection to the actual persona. [Nuance’s developer API](https://docs.nuancelabs.ai/) reserves Emma and Nora for the app. Substituting another system would answer a different question.
