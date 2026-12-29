# Offline assignment and release

The bundled `vault.json` is a demonstration. The public commitment is
`d78f4b5fcfca342a54a3f999a723ff076be2555e6d7f6af522577c11f4824c40`.
Its private key is excluded from the project. The demonstration has no observations. Create a fresh vault for live data.

## Before the first call

An independent custodian works on their own computer. Arrange Python 3.11+ and the `cryptography` package before disconnecting. The tested version is 50.0.0. Put `vault.py`, `ids.json`, and `credits.csv` together in a working directory. The custodian does not need the photographs. Keep private files on an encrypted, offline volume outside all repositories and sync services.

From that working directory, choose a fresh location for the secret. The example uses a private home directory on a Unix-like computer.

```sh
umask 077
mkdir -p "$HOME/.rv-private"
python vault.py create --ids ids.json --credits credits.csv \
  --vault study-vault.json --secret "$HOME/.rv-private/study.key"
```

Each of 200 distinct six-digit codes gets one independent, uniformly sampled slot out of five. Both personas receive the same underlying target. The public file stores the encrypted map, its full commitment, the IDs and the exact manifest digest. The standard AES-256-GCM implementation authenticates the metadata and ciphertext. Nonces and 256-bit secrets are fresh for each vault. The secret never belongs in the operator app.

Before trials, freeze and timestamp the study vault, plan hash, manifest hash, hypotheses and analysis. Send the operator the public vault or its commitment, never the private key. Archive the secret offline. Losing it prevents recovery. Give the judge only the anonymized responses and ordered alternatives, withhold persona, prompt, code and key, and preserve identical bytes of the frozen data files.

## Release only after both locks

The custodian checks the original time-stamped documents and the evidence that all 400 prompts were delivered. Retain an independently witnessed digest for both locks. The release script expects UTF-8 JSON and hashes the **exact file bytes**, including any final newline.

- `plan.json` contains the 400 scheduled entries with unique judge aliases. Each code has one response per persona in a shared mode, with 100 codes per mode.
- `responses.json` contains `plan_sha256`, `commitment` and a `rows` array in sequence order, 1–400. Each row has integer `seq`, a nonempty `source`, a string `response`, and a delivered status of `response`, `refusal` or `silence`. A response needs nonblank content. An undelivered item prevents release.
- `judging.json` contains `responses_sha256` and a `ranks` object. Each alias maps to a permutation string of the digits 1–5 in best-first order using the displayed positions. For refusal or silence, use the placeholder `12345` and score an automatic miss.

```sh
python vault.py reveal --vault study-vault.json --secret "$HOME/.rv-private/study.key" \
  --plan plan.json --responses responses.json --judging judging.json \
  --out "$HOME/.rv-private/answers.json"
```

The release tool checks the files before it reads the private key. It then authenticates the vault, checks the committed map and writes the map to a fresh path. The digest of this output must equal the pre-call commitment. The commitment is lowercase SHA-256 of the UTF-8 bytes of the sorted ID-to-slot JSON object, compact separators, no final newline. Release the verified answer map to the scorer only after the locks. Never release the encryption secret.

The checks detect missing rows, changed linked files and an invalid vault. They cannot authenticate a conversation, prove when files were created, or stop a person who has the key from decrypting outside the program. Independent custody and timestamped records are essential to the experimental claim.
