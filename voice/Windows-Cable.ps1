# Windows PowerShell 5.1 or PowerShell 7 on Windows. One local file per run.
[CmdletBinding(DefaultParameterSetName='List')]
param(
    [Parameter(ParameterSetName='List')] [switch] $List,
    [Parameter(Mandatory,ParameterSetName='Test')] [switch] $Test,
    [Parameter(Mandatory,ParameterSetName='Trial')] [string] $Prompt,
    [Parameter(Mandatory,ParameterSetName='Test')]
    [Parameter(Mandatory,ParameterSetName='Trial')]
    [ValidateRange(0,65534)] [int] $OutputId
)
$ErrorActionPreference = 'Stop'
if ($env:OS -ne 'Windows_NT') { throw 'This helper needs Windows.' }

if (-not ('StudyCable' -as [type])) {
Add-Type -TypeDefinition @'
using System;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
[assembly:DefaultDllImportSearchPaths(DllImportSearchPath.System32)]

public static class StudyCable {
    const string dll = "winmm.dll";
    [DllImport(dll)] static extern uint waveOutGetNumDevs();
    [DllImport(dll)] static extern uint waveInGetNumDevs();
    [DllImport(dll)] static extern uint waveOutGetDevCapsW(IntPtr id, [Out] byte[] p, uint n);
    [DllImport(dll)] static extern uint waveInGetDevCapsW(IntPtr id, [Out] byte[] p, uint n);
    [DllImport(dll)] static extern uint waveOutOpen(out IntPtr h, uint id, byte[] fmt, IntPtr cb, IntPtr user, uint flags);
    [DllImport(dll)] static extern uint waveOutPrepareHeader(IntPtr h, IntPtr hdr, uint n);
    [DllImport(dll)] static extern uint waveOutWrite(IntPtr h, IntPtr hdr, uint n);
    [DllImport(dll)] static extern uint waveOutReset(IntPtr h);
    [DllImport(dll)] static extern uint waveOutUnprepareHeader(IntPtr h, IntPtr hdr, uint n);
    [DllImport(dll)] static extern uint waveOutClose(IntPtr h);
    static void Check(uint result) {
        if (result != 0) throw new Exception("WinMM error " + result + ". Check the cable. No automatic retry.");
    }
    static string Name(IntPtr id, bool mic) {
        // WAVEINCAPSW and WAVEOUTCAPSW both store a 32-WCHAR name at offset 8.
        byte[] b = new byte[84];
        Check(mic ? waveInGetDevCapsW(id,b,80) : waveOutGetDevCapsW(id,b,84));
        return Encoding.Unicode.GetString(b,8,64).Split('\0')[0].TrimEnd();
    }
    public static string[] Names(bool mic) {
        string[] names = new string[mic ? waveInGetNumDevs() : waveOutGetNumDevs()];
        for (int i=0; i<names.Length; i++) names[i] = Name(new IntPtr(i),mic);
        return names;
    }
    static string Expected(string side, string number) {
        // WinMM truncates endpoint labels to 31 characters.
        return ("CABLE " + side + " (" + number + "VB-Audio Virtual Cable)").Substring(0,31).TrimEnd();
    }
    public static string Pair(int id) { return Verify(id,IntPtr.Zero); }
    static string Verify(int id, IntPtr handle) {
        string[] outs = Names(false), ins = Names(true);
        if (id<0 || id>=outs.Length) throw new Exception("Invalid playback number. Run -List again.");
        Match m = Regex.Match(outs[id], @"^CABLE Input \(([0-9]{1,2}- )?VB-Audio ");
        string number = m.Groups[1].Value;
        string output = Expected("Input",number), mic = Expected("Output",number);
        int inputId = Array.IndexOf(ins,mic);
        if (!m.Success || outs[id]!=output || Array.IndexOf(outs,output)!=Array.LastIndexOf(outs,output)
            || inputId<0 || inputId!=Array.LastIndexOf(ins,mic))
            throw new Exception("Select a unique standard VB-CABLE pair. No fallback to speakers.");
        if (handle!=IntPtr.Zero && Name(handle,false)!=output) throw new Exception("Open device differs from the selected cable.");
        return "Playback [" + id + "] " + output + "  ->  microphone [" + inputId + "] " + mic;
    }
    public static void Validate(byte[] b) {
        if (b.Length<=44 || b.Length>44+32000*30 || b.Length%2!=0 ||
            Encoding.ASCII.GetString(b,0,4)!="RIFF" || BitConverter.ToInt32(b,4)!=b.Length-8 ||
            Encoding.ASCII.GetString(b,8,8)!="WAVEfmt " || BitConverter.ToInt32(b,16)!=16 ||
            BitConverter.ToInt16(b,20)!=1 || BitConverter.ToInt16(b,22)!=1 ||
            BitConverter.ToInt32(b,24)!=16000 || BitConverter.ToInt32(b,28)!=32000 ||
            BitConverter.ToInt16(b,32)!=2 || BitConverter.ToInt16(b,34)!=16 ||
            Encoding.ASCII.GetString(b,36,4)!="data" || BitConverter.ToInt32(b,40)!=b.Length-44)
            throw new Exception("Expected an unmodified operator WAV, mono 16 kHz 16-bit PCM.");
    }
    public static void Play(int id, string confirmedPair, byte[] b) {
        bool acquired;
        using (Mutex guard = new Mutex(true,@"Local\BlindStudyCablePlayback",out acquired)) {
            if (!acquired) throw new Exception("Another cable playback is in progress.");
            try { Send(id,confirmedPair,b); } finally { guard.ReleaseMutex(); }
        }
    }
    static void Send(int id, string confirmedPair, byte[] b) {
        Validate(b);
        if (Pair(id)!=confirmedPair) throw new Exception("Device list changed. Stopping.");
        byte[] fmt = new byte[18];
        Array.Copy(b,20,fmt,0,16);
        IntPtr h, hdr=IntPtr.Zero, pcm=IntPtr.Zero;
        // WAVEHDR has four pointer-sized fields and four DWORD fields.
        uint size = (uint)(4*IntPtr.Size + 16);
        bool prepared = false;
        Check(waveOutOpen(out h,(uint)id,fmt,IntPtr.Zero,IntPtr.Zero,0));
        try {
            if (Verify(id,h)!=confirmedPair)
                throw new Exception("Open device does not match the selected pair. Stopping.");
            pcm=Marshal.AllocHGlobal(b.Length-44);
            Marshal.Copy(b,44,pcm,b.Length-44);
            hdr=Marshal.AllocHGlobal((int)size);
            Marshal.Copy(new byte[size],0,hdr,(int)size);
            Marshal.WriteIntPtr(hdr,pcm);
            Marshal.WriteInt32(hdr,IntPtr.Size,b.Length-44);
            Check(waveOutPrepareHeader(h,hdr,size));
            prepared=true;
            Check(waveOutWrite(h,hdr,size));
            Stopwatch clock=Stopwatch.StartNew();
            while ((Marshal.ReadInt32(hdr,2*IntPtr.Size+8) & 1)==0) { // WHDR_DONE
                if (clock.ElapsedMilliseconds>5000+b.Length/32) throw new Exception("Playback timed out.");
                Thread.Sleep(25);
            }
        } finally {
            if (prepared) waveOutReset(h);
            uint released=prepared ? waveOutUnprepareHeader(h,hdr,size) : 0;
            uint closed=waveOutClose(h);
            if (released==0) { Marshal.FreeHGlobal(hdr); Marshal.FreeHGlobal(pcm); }
            Check(released);
            Check(closed);
        }
    }
}
'@
}

if ($PSCmdlet.ParameterSetName -eq 'List') {
    foreach ($mic in $false,$true) {
        $devices = @([StudyCable]::Names($mic))
        if ($mic) { 'Recording devices' } else { 'Playback devices' }
        for ($i = 0; $i -lt $devices.Length; $i++) { "  [$i] $($devices[$i])" }
    }
    return
}

$pair = [StudyCable]::Pair($OutputId)
if ($Test) {
    $path = Join-Path $PSScriptRoot 'Voice-check.wav'
    $code = 'TEST'
} else {
    if ($Prompt -match '^[\\/]{2}|::') { throw 'Choose a local file.' }
    $path = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Prompt)
}
if ($path -notmatch '^[a-z]:[\\/]' -or
    [IO.DriveInfo]::new([IO.Path]::GetPathRoot($path)).DriveType -eq 'Network') { throw 'Choose a local drive.' }
$file = Get-Item -LiteralPath $path -ErrorAction Stop
if ($file -isnot [IO.FileInfo] -or $file.Length -gt 960044) { throw 'Choose a single local operator WAV.' }
if (-not $Test) {
    if ($file.Name -notmatch '^Prompt-([0-9]{1,3})\.wav$') { throw 'Expected Prompt-NNN.wav.' }
    $code = [int]$Matches[1]
    if ($code -lt 1 -or $code -gt 400) { throw 'Trial must be in the range 1 to 400.' }
}
$wav = [IO.File]::ReadAllBytes($file.FullName)
[StudyCable]::Validate($wav)
if ($Test -and $wav.Length -gt 192044) { throw 'Calibration must be six seconds or shorter.' }
Write-Host $pair
Write-Host ("{0}  ({1:N1} seconds)" -f $file.FullName,(($wav.Length-44)/32000))
if (-not $Test) { Write-Host 'Check the trial, session and unused status in the operator log before playing.' }
$answer = Read-Host "Type PLAY $code to send this file once, or press Enter to cancel"
if ($answer -cne "PLAY $code") { Write-Host 'Cancelled.'; return }
[StudyCable]::Play($OutputId, $pair, $wav)
Write-Host 'Local playback finished. Verify reception separately.'
