#!/usr/bin/env bash
# Session-only virtual cable for PulseAudio or PipeWire's PulseAudio service.
#   bash devices.sh start       Keep the cable open until Enter, EOF or Ctrl+C
#   bash devices.sh self-test   Verify with a short synthetic tone, then remove
set -euo pipefail
export LC_ALL=C
sink=BlindStudyOut
source_name=BlindStudyMic
owner="BlindStudy_${BASHPID}_${RANDOM}_${RANDOM}"
sink_id=''
source_id=''
die() { printf 'Error: %s\n' "$*" >&2; exit 1; }

# Both module ID and a unique marker must still match on the current server.
owned() {
    pactl list short modules | awk -v id="$1" -v module="$2" -v token="$owner" '
        $1 == id && $2 == module && index($0, token) { seen=1 }
        END { exit !seen }'
}
remove_ours() {
    [[ -n "$1" ]] || return 0
    if [[ "$1" =~ ^[0-9]+$ ]] && owned "$1" "$2" && pactl unload-module "$1"; then return 0; fi
    printf 'Could not verify or remove session module %s (ID %s). Check your audio server.\n' "$2" "$1" >&2
    return 1
}
cleanup() {
    local status=$?
    trap - EXIT
    trap '' INT TERM HUP
    remove_ours "$source_id" module-remap-source || status=1
    remove_ours "$sink_id" module-null-sink || status=1
    exit "$status"
}

# Never open an existing device as part of a test, even if its name matches.
named_endpoint() {
    pactl list "$1" | awk -v name="$2" -v token="$owner" '
        $1=="Name:" { target=($2==name) }
        target && index($0,token) { seen=1 }
        END { exit !seen }'
}
verify() {
    owned "$sink_id" module-null-sink && owned "$source_id" module-remap-source &&
    named_endpoint sinks "$sink" && named_endpoint sources "$source_name"
}

case "${1:-start}" in
    start|self-test) ;;
    *) die 'Usage: bash devices.sh [start|self-test]' ;;
esac
(( $# <= 1 )) || die 'Expected only start or self-test.'
command -v pactl >/dev/null || die 'Install the PulseAudio utilities (pactl) for your distribution.'
sinks=$(pactl list short sinks) || die 'Cannot connect to the audio server.'
sources=$(pactl list short sources) || die 'Cannot query the audio server.'
if awk -v sink="$sink" -v mic="$source_name" '
    $2==sink || $2==sink".monitor" || $2==mic { seen=1 }
    END { exit !seen }' <<<"$sinks
$sources"; then
    die 'A Blind Study device already exists. Close the existing session first.'
fi

trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP
sink_id=$(pactl load-module module-null-sink sink_name="$sink" rate=48000 channels=1 channel_map=mono \
    "sink_properties=\"device.description='Blind Study Playback' study.owner=$owner priority.session=1\"") ||
    die 'Cannot create the temporary playback device.'
source_id=$(pactl load-module module-remap-source master="$sink.monitor" source_name="$source_name" \
    "source_properties=\"device.description='Blind Study Microphone' study.owner=$owner priority.session=1\"") ||
    die 'Cannot create the temporary microphone.'
verify || die 'The server did not expose the expected private module markers. Stopping.'
printf 'Playback: Blind Study Playback (%s)\nMicrophone: Blind Study Microphone (%s)\n' "$sink" "$source_name"
printf 'Choose these devices in the two apps. This helper never sets system defaults.\n'

test_route() {
    command -v python3 >/dev/null && command -v pacat >/dev/null ||
        die 'The optional routing test requires python3 and pacat.'
    verify || die 'Unable to verify both session devices. No test performed.'
    printf 'Testing only the virtual playback and microphone pair...\n'
    python3 - "$sink" "$source_name" <<'PY'
import array, math, select, subprocess, sys, threading, time

# No default device fallbacks. The short microphone sample stays in memory.
sink, mic = sys.argv[1:]
rate = 48000
args = ['pacat', '--raw', '--format=s16le', '--rate=48000', '--channels=1',
        '--latency-msec=90', '--property=node.dont-reconnect=true']
phase = 2 * math.pi * 720 / rate
tone = array.array('h', (round(4000 * math.sin(phase * i)) for i in range(19200)))
if sys.byteorder != 'little':
    tone.byteswap()
data = bytearray()
with subprocess.Popen(args + ['--record', '--device=' + mic], stdout=subprocess.PIPE) as rec:
    def collect():
        data.extend(rec.stdout.read(rate * 2 * 6))
    worker = threading.Thread(target=collect)
    try:
        select.select([rec.stdout], [], [], 2.5)
        worker.start()
        if rec.poll() is not None:
            sys.exit('The virtual microphone could not be opened.')
        subprocess.run(args + ['--playback', '--device=' + sink], input=tone.tobytes(),
                       check=True, timeout=5)
        time.sleep(.5)
    finally:
        rec.terminate()
        try:
            rec.wait(timeout=1)
        except subprocess.TimeoutExpired:
            rec.kill()
        if worker.ident is not None:
            worker.join()
samples = array.array('h')
samples.frombytes(data[:len(data) // 2 * 2])
if sys.byteorder != 'little':
    samples.byteswap()

# Require 200 ms of a strong match at the test frequency.
size = 2400
sine = [math.sin(phase * i) for i in range(size)]
cosine = [math.cos(phase * i) for i in range(size)]
matches = 0
for i in range(0, len(samples) - size + 1, size):
    chunk = samples[i:i + size]
    energy = sum(x*x for x in chunk)
    peak = sum(x*y for x, y in zip(chunk, sine))**2 + sum(x*y for x, y in zip(chunk, cosine))**2
    if energy > 30**2 * size and 2 * peak > .85 * size * energy:
        matches += 1
if matches < 4:
    sys.exit('No reliable 720 Hz match. Check the virtual microphone and playback levels.')
print('Passed: 720 Hz tone reached BlindStudyMic from BlindStudyOut.')
PY
}

if [[ ${1:-start} == self-test ]]; then
    test_route
    exit 0
fi
while true; do
    printf 'Press Enter to remove both devices, or type t then Enter to test. '
    IFS= read -r action || break
    case "$action" in
        '') break ;;
        t|T) test_route ;;
    esac
done
