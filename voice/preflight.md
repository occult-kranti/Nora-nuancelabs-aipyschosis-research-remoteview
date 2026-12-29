# Voice preflight · 29 December 2026

**This is a transport test.** No Nuance response was generated. No purchase, API request or paid speech synthesis was made by these tools. The actual service requires a different browser session with a working input. The authorized guest attempt reached a microphone block with the camera off.

| Persona | Wording | Required | Verified deliveries | Hits | Misses |
|---|---|---:|---:|---|---|
| Emma | Analyze | 100 | 0 | unscored | unscored |
| Emma | Intuitive | 100 | 0 | unscored | unscored |
| Nora | Analyze | 100 | 0 | unscored | unscored |
| Nora | Intuitive | 100 | 0 | unscored | unscored |

## Test ledger

1. **Render check.** In a local Chromium file with network off, `test_speech.py` rendered 400 disposable prompts, 100 per persona and wording. Each of 200 distinct sample hashes occurred in its matched pair. With reproducibility seed 203055, duration ranged from 16.405 to 18.129 seconds. Total speech was 6,916.34 seconds, about 115.3 minutes, before answer and setup time. A new roster will vary. Peak magnitude was 23,472 in signed 16-bit samples. Minimum root mean square amplitude was 0.08266 of full scale. A changed prompt failed validation. Downloading a WAV left the checkpoint at 400 unrun items.
2. **Local audio server.** Two full unassigned test phrases were sent from paplay to a null sink with a remapped source. The initial 48 kHz server with 16 kHz files received audio but the signals did not align reliably under a single delay. At a matched 16 kHz with a longer buffer and startup interval, both PCM arrays matched exactly after trimming the leading and trailing capture padding. These changes were made together. Do not attribute the improvement to sample rate alone. There is no claim about call quality, speech recognition accuracy or hardware routing.

| Dummy prompt | PCM samples | Reconstructed WAV SHA-256, identical to source |
|---|---:|---|
| Analyze, 765128 | 285740 | 54f65b7c8ebcf700f86f212ac3f049ae8b2af2ae61f11f1f5c19f606493ad064 |
| Intuitive, 349036 | 269961 | d0aa2eaf98a1b7e2254fc0f59522123e3383f0551c2a4078b628ca6c0815830a |

3. **Browser boundary.** The local headless binary did not support the optional Chromium file-backed microphone check. Its media request returned NotSupportedError. The hosted browser is a different environment and could not use the local PulseAudio device. No attempt is classified as refusal or silence.
4. **Safeguards.** Local offline browser checks used synthetic records to verify journal resume, legacy manual-only mode, interrupted playback, malformed journals, duplicate evidence, blank answers and lock eligibility. Mock device cases checked early output failure, autoplay rejection and interruptions. Signal unit checks distinguished the calibration frequencies at 16, 44.1, 48 and 96 kHz. The GUI requires a foreground tab for this timed test. The scripts cannot prevent loading an older copy of a checkpoint or playing a previously exported file.
5. **Platform coverage.** The Linux device helper passed a dedicated 720 Hz test on PulseAudio with module cleanup and duplicate-session rejection. Windows helper review included a separate check of three WAV inputs and 132 mutated headers. Windows PowerShell, a physical Windows host, VB-CABLE, BlackHole and PipeWire were unavailable for end-to-end testing. No human listening or remote transcription test is inferred.

The optional --pulse test in the repository repeats the two modes with the same dummy code for both. It uses a disposable local audio daemon with a random cookie, an IPv4 loopback socket and no hardware devices. No website is connected.

During a repeat under simultaneous CPU model training, the 500 ms buffer passed the analytical prompt and the first-impression prompt failed the exact check (correlation 0.529). The offline test now reserves 1,800 ms of buffering and more capture padding. This is one reason to run the call on a quiet machine, check the actual delivery and leave any truncated trial unresolved.

The buffered repeat passed during inference. Both files used the same unassigned code 765128. The input and microphone output matched byte for byte for the full 285,740 and 270,248 samples, respectively. This is one successful repeat under these conditions. It cannot estimate a dropout rate.
