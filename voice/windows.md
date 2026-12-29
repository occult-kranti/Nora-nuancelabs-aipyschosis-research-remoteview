# Windows playback with VB-CABLE

This optional helper sends one local WAV to an existing standard VB-CABLE pair. It uses Windows PowerShell 5.1 or PowerShell 7 and the built-in Windows audio API. It does not install a driver, change audio defaults, record anything, open a call or update the operator log.

1. Open PowerShell in the folder containing `Windows-Cable.ps1` and `Voice-check.wav`. List the numbered devices.

   ```powershell
   .\Windows-Cable.ps1 -List
   ```

2. Look for **CABLE Input** under playback and **CABLE Output** under recording. Windows may shorten the names. Use the **playback** number in place of `3` below. Before any call, open the input level meter for CABLE Output in Windows Sound settings.

   ```powershell
   .\Windows-Cable.ps1 -OutputId 3 -Test
   ```

   Check both displayed names, type `PLAY TEST` and watch the meter. Stop if the meter stays flat, the wrong device reacts or the pair is ambiguous. Keep speaker monitoring off. Recheck the device numbers after reconnecting audio equipment.

3. For an authorized trial, select **CABLE Output** as the receiving app's microphone. Keep its speaker output on headphones. Export that trial's **Prompt WAV** from the operator page and verify the trial number, unused status and session. Use its exact local path.

   ```powershell
   .\Windows-Cable.ps1 -OutputId 3 -Prompt "$HOME\Downloads\Prompt-001.wav"
   ```

   Type `PLAY 1` for trial 1, or press Enter to cancel. The helper accepts `Prompt-1.wav` through `Prompt-400.wav`, including three-digit padding. It checks the filename and WAV format only. Record the attempt in the private log, including any interruption. Avoid replaying an uncertain attempt.

Only the standard named pair is supported. Playback completion confirms a local write. It cannot confirm receipt by another app. This helper has not been tested on Windows hardware.
