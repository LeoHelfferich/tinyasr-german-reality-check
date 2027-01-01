# TinyASR vs. Whisper auf Deutsch – Mini-Probe (30.12.2026)

Alles lokal auf der CPU, keine bezahlten APIs.

## Hardware
- Intel Xeon (KVM), 8 Kerne / 8 Threads, AVX-512 VNNI
- 15 GiB RAM, kein Swap
- Alle Modelle mit 4 Threads
- Die VM war während der Läufe durch andere Prozesse mitbenutzt (Load ca. 4–6). Die Geschwindigkeiten sind deshalb nur Richtwerte.

## Modelle
| Modell | Datei | Disk |
|---|---|---|
| TinyASR Deutsch | `models/fr-de.tzf.gz` (gemeinsames FR+DE-Paket, Sprache `de`) | 32.274.593 B = 32,3 MB = 30,8 MiB; entpackt 37,0 MB. SHA-256 identisch mit Hugging Face TelegramMessenger/TinyASR |
| TinyASR VAD | `silero_vad.onnx.gz` | 1,94 MB (2,2 MB entpackt), wird zusätzlich geladen |
| faster-whisper tiny | Systran/faster-whisper-tiny | 78,2 MB |
| faster-whisper base | | 147,9 MB |
| faster-whisper small | | 486,2 MB |
| faster-whisper large-v3-turbo | | 1.621,7 MB |

- TinyASR: Repo dkaraush/tinyasr, Commit c2e03f2 (29.12.2026). Es gibt kein CLI, nur eine Bibliothek. Deshalb eigenes kleines CLI `cli/` mit der Datei-API `Transcription` (voller Kontext, zweiter Durchgang), beam=4 (Standard), 4 Threads. Eingabe 16 kHz Mono.
- Build brauchte Rust 1.101 (das System-Rust 1.85 kann den Code nicht übersetzen). Build-Ausgabe: `cli/target/`.
- faster-whisper 1.2.1 / CTranslate2 4.9.5, language="de", beam_size=5, temperature=0.
- **Auffällig:** INT8 auf dieser CPU ist nicht deterministisch. Gleiche Datei, gleicher Aufruf, anderes Ergebnis, teils mit Ausgabemüll (z. B. Wiederholungsschleifen, fremde Schriftzeichen). Das passiert auch mit temperature=0, mit 1 Thread und mit erzwungenem AVX2/AVX-512. float32 war in allen Tests deterministisch. Deshalb: INT8 dreimal gelaufen (Mittelwert und Spanne), zusätzlich float32 als stabile Referenz.

## Testset (16 Clips, 16 kHz Mono WAV, zusammen 135,4 s)
- Block 1 Hochdeutsch: 4 echte Clips aus google/fleurs, de_de, Split test (alle als MALE markiert), 6–14 s.
- Block 2 Denglisch: 4 Sätze, **synthetisch** mit edge-tts (kostenlos), Stimmen de-DE-ChristophNeural und de-DE-TanjaNeural. Conrad/Katja/Killian sind in der aktuellen Stimmliste nicht mehr enthalten.
- Block 3 Zahlen: 4 Sätze, **synthetisch**, gleiche Stimmen.
- Block 4 Telefon: 4 andere echte FLEURS-Clips, mit ffmpeg Telefon-Bandpass (300–3400 Hz, 8 kHz, zurück auf 16 kHz) plus bandbegrenztes Rauschen bei 8,9–9,4 dB SNR (siehe degradation.json).

## Normalisierung
- Oberfläche: Kleinschreibung, Satzzeichen (auch Bindestriche) werden zu Leerzeichen, € → euro, % → prozent.
- Zahlen-normalisiert, zusätzlich: Tausenderpunkte entfernt (14.350 → 14350), Dezimalkomma → Punkt, „Euro und 80 Cent“ → 14350,80 Euro, „8 Uhr 45“ → 8:45, führende Null weg (08:45 → 8:45), „8.45“ als Uhrzeit akzeptiert, Ordnungszahlen (dritten → 3), ausgeschriebene deutsche Zahlwörter → Ziffern.
- Block 3 zusätzlich Schlüsselwert-Prüfung: 8 Werte (Betrag, Tag, Jahr, Uhrzeit, Version, Prozent, Ticket, PLZ).

## Ergebnisse
WER in %, zahlen-normalisiert (Oberfläche in Klammern). INT8 = Mittel aus 3 Läufen [Spanne].

| Modell | B1 Hochdeutsch | B2 Denglisch | B3 Zahlen | B4 Telefon | Gesamt | Tempo | Peak-RAM | Disk |
|---|---|---|---|---|---|---|---|---|
| TinyASR fr-de INT4 | 8,5 | 6,5 | 0,0 (6,2) | 31,7 | 14,3 (15,1) | 60,5× | 98 MiB | 32,3 MB |
| Whisper tiny INT8 | 27,6 | 41,3 | 34,1 (46,5) | 132,9 | 65,5 (67,4) | 25,6× | 261 MiB | 78,2 MB |
| Whisper tiny float32 | 26,8 | 41,3 | 28,6 (41,7) | 79,3 | 46,8 (48,8) | 21,6× | 456 MiB | 78,2 MB |
| Whisper base INT8 | 18,7 | 20,3 | 7,9 (25,7) | 105,7 [82,9–146,3] | 45,5 [37,3–59,5] | 17,5× | 347 MiB | 147,9 MB |
| Whisper base float32 | 19,5 | 23,9 | 7,1 (25,0) | 153,7 | 61,9 (64,0) | 13,3× | 658 MiB | 147,9 MB |
| Whisper small INT8 | 9,8 | 10,1 | 3,2 (9,0) | 36,6 | 17,5 (18,2) | 9,2× | 792 MiB | 486,2 MB |
| Whisper small float32 | 9,8 | 6,5 | 4,8 (10,4) | 37,8 | 17,5 (18,2) | 4,4× | 2.095 MiB | 486,2 MB |
| Whisper large-v3-turbo INT8 | 5,7 [4,9–7,3] | 2,2 | 0,0 (10,4) | 61,8 [23,2–139,0] | 22,4 [9,5–48,0] | 2,9× | 2.011 MiB | 1.621,7 MB |
| Whisper large-v3-turbo float32 | 4,9 | 2,2 | 0,0 (10,4) | 22,0 | 9,1 (10,9) | 1,3× | 6.648 MiB | 1.621,7 MB |

Block-3-Schlüsselwerte richtig: TinyASR 8/8, turbo 8/8, small 8/8, base 6/8, tiny 3/8 (INT8) bzw. 4/8 (float32).

Tempo = Audio-Dauer / reine Inferenzzeit, ohne Modell-Laden. Peak-RAM = maximaler RSS des Prozesses inklusive Modell.

## Beispiele
- Denglisch b2_01 „Wir mergen den Pull Request, sobald die CI/CD-Pipeline grün ist.“
  - TinyASR: „Wir mergen den Pull-Request, sobald die CD-Pipeline grün ist.“
  - small: „Wir mögen den Pull-Request, sobald die CI-CD Pipeline grün ist.“
  - turbo: „Wir merchen den Pull-Request, sobald die CI-CD-Pipeline grün ist.“
- Denglisch b2_04 „… muss DSGVO-konform sein …“
  - TinyASR: „DSG vorkonformen“; small: „DSG-FO-konform“; turbo: „DSGVO-konform“
- Denglisch b2_03 „RAG-Evaluation“: TinyASR „RAG-Evaluation“, small „RG-Evaluation“, turbo „RAG Evaluation“.
- Zahlen b3_04 „Das Ticket 48291 geht an die Postleitzahl 91052 in Erlangen.“
  - TinyASR: korrekt.
  - base: „Das Ticket 8.40.291 geht an die Postleizahlen 9.052 in Erlangen.“
  - tiny: „Das Digit 8 und 40.291 geht an die Postlarzahl 9152 in Erlangen.“
  - turbo: „Ticket 48.291“ (nur Schreibweise).
- Zahlen b3_02 „… 3. Januar 2027 …“: tiny „dritten Januar 2007 und 20“ (echter Fehler), TinyASR und turbo korrekt.
- Telefon b4_01 „… selbst ein großer Dinosaurier wie der T. Rex war ihm nicht gewachsen.“
  - TinyASR: „… selbst ein roter Dinosaurier wie der Tyres, bei ihm nicht zu wachsen.“
  - turbo: „… Selbst ein roter dinosaurier wie der Tier war ihm nicht gewachsen.“
  - base: „Es wird auch alle Tage, was in Wasser kamen. Werden und woher in den Land wieder hier ist, war in Luft zu basteln.“
- Telefon b4_04: TinyASR nur „Nährentätigkeit“ statt „Nierentätigkeit“, turbo korrekt; base float32 wiederholt „von der Kratabindung“ über 20-mal (Halluzinationsschleife).

## Dateien
- testset.json, degradation.json
- raw/raw_tinyasr.json, raw/raw_whisper_*_int8_rep1..3.json, raw/raw_whisper_*_float32.json
- results.json, transcripts.csv
- scripts: scripts/mini-probe/
