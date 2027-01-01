# TinyASR (32 MB) vs. Whisper auf Deutsch – voller Lauf (30.12.2026)

Alles lokal auf der CPU, keine bezahlten APIs.

## Testset (80 Clips, 16 kHz Mono WAV, zusammen 705,6 s)
- B1 Hochdeutsch: 20 echte FLEURS de_de test Clips, 6–14 s, Seed 20261230, ohne die 8 FLEURS-Clips der Mini-Probe.
- B2 Denglisch: 14 Sätze, edge-tts (de-DE-ChristophNeural / de-DE-TanjaNeural), davon die 4 Sätze der Mini-Probe neu erzeugt.
- B3 Zahlen: 14 Sätze, edge-tts, davon die 4 der Mini-Probe; 35 Schlüsselwerte.
- B4 Telefon: 20 andere echte FLEURS-Clips (disjunkt zu B1, andere Satz-IDs), ffmpeg Telefon-Bandpass 300–3400 Hz, 8 kHz -> 16 kHz, plus bandbegrenztes Rauschen 8,0–10,0 dB SNR (degradation.json).
- B5 Leo sauber: 6 Sätze aus der Sprachmemo des Autors (Audio nicht veröffentlicht).
- B6 Leo Telefon: dieselben 6 Sätze mit derselben Degradierung wie B4.

## Leo-Schnitt und Referenzprüfung
Schnitte siehe author_cuts.json (0,25 s Rand).
- Satz 1–5: wie vorgegeben. TinyASR schrieb in Satz 4 „geht dann die“, Whisper turbo und small „geht an die“; die Wellenform zeigt keine zusätzliche Silbe, Referenz bleibt „an“.
- Satz 6: vor „Deployment“ ist ein zusätzliches Wort mit kurzer Pause zu hören (ca. 1,46–1,80 s im Clip, Pause bis 2,02 s). TinyASR: „Developed Deployment“, Whisper turbo/small: „Develop Deployment“. Referenz angepasst auf „Das Develop Deployment lief eben durch“.

## Ergebnisse
WER in %, zahlen-normalisiert (Oberfläche in Klammern).

| Modell | B1 Hochdeutsch | B2 Denglisch | B3 Zahlen | B4 Telefon | B5 Leo sauber | B6 Leo Telefon | Gesamt | Tempo | Peak-RAM | Disk |
|---|---|---|---|---|---|---|---|---|---|---|
| TinyASR fr-de INT4 | 8,6 (8,9) | 11,4 (11,4) | 2,4 (5,9) | 26,6 (27,0) | 5,2 (7,4) | 47,4 (46,7) | 16,6 (17,3) | 59,8× | 104 MiB | 32,3 MB |
| Whisper tiny float32 | 29,3 (29,8) | 27,2 (27,2) | 37,7 (41,9) | 102,9 (102,6) | 40,5 (40,2) | 141,4 (142,6) | 62,4 (63,0) | 22,7× | 465 MiB | 78,2 MB |
| Whisper base float32 | 23,7 (24,2) | 22,3 (22,3) | 19,2 (30,1) | 106,5 (106,5) | 30,2 (30,3) | 144,8 (181,1) | 58,4 (62,9) | 12,7× | 660 MiB | 147,9 MB |
| Whisper small float32 | 11,0 (11,3) | 12,9 (12,9) | 10,2 (11,3) | 41,2 (41,1) | 10,3 (11,5) | 75,0 (73,0) | 25,5 (25,6) | 4,1× | 2095 MiB | 486,2 MB |
| Whisper large-v3-turbo float32 | 5,6 (5,9) | 6,4 (6,4) | 5,4 (8,1) | 16,3 (16,3) | 3,4 (3,3) | 40,5 (39,3) | 11,7 (12,0) | 1,3× | 6648 MiB | 1621,7 MB |

Schlüsselwerte:
- B3 (35 Werte): TinyASR 35/35, turbo 34/35, small 34/35, base 30/35, tiny 17/35.
- Leo 04+05 sauber (8 Werte): TinyASR 8/8, turbo 8/8, small 6/8, base 4/8, tiny 3/8.
- Leo 04+05 Telefon (8 Werte): turbo 6/8, TinyASR 3/8, small 3/8, base 1/8, tiny 1/8.

TinyASR zweimal gelaufen: Transkripte identisch.
