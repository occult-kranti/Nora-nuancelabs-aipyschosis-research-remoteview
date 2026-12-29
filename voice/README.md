# Local voice for the paired study

**0 of 200 Emma and 0 of 200 Nora prompts were delivered.** The hosted guest browser rejected microphone access. Its audio devices are separate from the software-only audio server used for testing. A locally working cable cannot supply that browser. The [developer API](https://docs.nuancelabs.ai/) reserves both characters for the app. There is no accuracy estimate, scored miss or persona comparison from this access check.

## Start on Windows

Use one [standard VB-CABLE](https://vb-audio.com/Cable/) from the vendor, subject to its donationware terms. The offline tool requires no paid voice, transcription, model or API services. Confirm the free option applies to your use. Stop at any payment, capacity or access restriction. No VB-CABLE driver is bundled. The lab does not guarantee that 400 free sessions will be available.

1. Have an independent custodian prepare a **new** mixed study using **Custody** on a different offline device. The operator gets only the operator JSON. Read the [protocol](../research/protocol.md) first. Keep practice images, results and the target key away from the operator and the call.
2. Save the [HTML program](../Blind-Image-Lab.html) as **Operator.html** and open the local file in a current desktop Chromium browser. The Windows package already opens on **Record**. Keep ordinary playback on headphones. Close other audio sources. Avoid sending desktop audio to the cable.
3. With no call connected, click **Find devices**. The permission request may briefly open the current default microphone to get device labels. No audio is saved or sent by the lab. Select **CABLE Input** for the lab to play into and **CABLE Output** for the lab to listen to. Click **Test cable**. The lab checks for a quiet line followed by three ordered tones and speech. Disconnecting devices clears verification. A passed check establishes only the local route.
4. Select **CABLE Output** as the [call browser’s microphone](https://support.google.com/chrome/answer/2693767?hl=en). Confirm feedback is off and the call’s speaker remains on headphones. Leave the camera off. If device selection is unavailable, use the [optional Windows helper](windows.md) and **Test WAV** with a Windows input meter. Never run a cable test during an active call.
5. Load the operator file. Check the designated persona and open a fresh, authorized free interaction with [Nuance](https://app.nuancelabs.ai/). Check consent, recording rights and current [terms](https://app.nuancelabs.ai/terms), [acceptable use](https://app.nuancelabs.ai/acceptable-use), [privacy](https://app.nuancelabs.ai/privacy) and [recording notice](https://app.nuancelabs.ai/recording-consent). Verify the endpoint for this site. Avoid other speaking, video, screen sharing and prior context. If the platform cannot supply a clean session, leave the item unresolved.
6. Confirm the fresh session and click **Speak this prompt once**. No tones are in the study prompts. Playback logs document the local attempt. Only corroborated delivery can count. Record the first answer verbatim and give the item a unique private evidence reference. Save progress often and use the latest checkpoint. A fresh operator file has no memory of previous attempts. Never play both a WAV and an in-browser prompt. Never retry a delivered or uncertain item.
7. The response window starts after verified prompt completion. Record the first uninterrupted answer beginning within 30 seconds, up to 60 seconds of speech. A failed connection, interruption or absent evidence remains unscored. Preserve pure refusals and verified silence according to the protocol. Keep all private files offline, including progress and playback histories. The in-browser history cannot track external WAV playback. Older checkpoints lacking playback history are for manual logging only.
8. Once all 400 items are verified, lock replies and have a separate judge rank the candidates while blinded. The custodian reveals after the second lock. The private report provides every selection, rank and disposition. Before considering publication, use the local script below on the **Full JSON** export and independently review the source evidence.

This tool never opens a provider page, initiates an interaction, extracts replies or bypasses a limit. The condition names refer to prompt wording. We cannot switch either product’s internal reasoning on or off. Review permissions for a high-volume study before launch.

## Data release

```sh
python voice/voice_summary.py /path/to/recorded.json /path/to/new-report-directory
python voice/test_voice_summary.py
```

The script checks design balance, code and trial pairing, response references, rankings, the 400 outcomes and aggregate statistics. It rejects simulations and incomplete reports. It writes a coded outcomes.csv plus summary.json with no original trial order, codes, free text, audio, source references or secret material. A fabricated internally consistent report can still pass. Check private originals and commitments independently, then review the derived files for disclosure risk. Nothing uploads automatically.

## Other desktops

- Run `bash voice/devices.sh start` on a PulseAudio desktop. Select **Blind Study Playback** and **Blind Study Microphone**. Type `t` and Enter to check the connection or just Enter to remove both devices. A one-shot check is `bash voice/devices.sh self-test`. It needs pactl, pacat and Python 3. The helper verifies the modules it created. It does not change defaults. [PipeWire](https://docs.pipewire.org/page_pulse_modules.html) offers Pulse compatibility, untested here.
- A macOS user can test the 2-channel device from [BlackHole](https://github.com/ExistentialAudio/BlackHole). This platform and Windows have not been verified on hardware.

## Speech source and reproduction

The frozen bank contains 15 generated speech fragments including all digits, both instructions, fixed opening, fixed ending and audio check. Each WAV is assembled offline as 16 kHz mono signed 16-bit PCM. The program compares the bank wording to the canonical trial prompt before synthesis. Matched trials reuse the same rendering. Only the task code and wording can change. The voice is a generic English TTS voice. No persona voice, provider audio or private conversation was used to build it.

Generated with [Piper](https://github.com/OHF-Voice/piper1-gpl), the [en_US-ljspeech-medium voice](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/ljspeech/medium) and [LJ Speech](https://keithito.com/LJ-Speech-Dataset/). See [model card](https://huggingface.co/rhasspy/piper-voices/blob/main/en/en_US/ljspeech/medium/MODEL_CARD) and source dataset terms. The model and engine are separate downloads if rebuilding. The HTML already contains the speech. Install Python 3.12, piper-tts 1.4.1, ONNX Runtime 1.32.0, NumPy, SciPy and FFmpeg with libmp3lame only to regenerate. Put the .onnx and .onnx.json together. The script verifies both input files. Re-synthesis can differ. Preserve the original bank for a running study.

```sh
python voice/make_bank.py /path/to/en_US-ljspeech-medium.onnx
python lab/build.py
python voice/test_speech.py
```

The last test requires Python Playwright plus installed Chromium. Set BROWSER_BIN if necessary. It generates a throwaway test schedule and uses a private offline page. The optional --pulse extension requires Linux PulseAudio, NumPy and SciPy. It starts an isolated instance with no hardware audio. The optional --file-mic check requires a Chromium build supporting test WAV input and does not visit a provider. See the [test record](preflight.md) for the limitations observed here.
