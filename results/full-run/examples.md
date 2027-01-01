# Full run: error examples

Selected transcripts from `results/full-run/transcripts.csv`. All model transcripts for all 80 clips are in that file; the author's twelve clips are listed with per-clip WER in `leo_clips.md`.

## Denglisch (block 2)

**b2_01**, reference: "Wir mergen den Pull Request, sobald die CI/CD-Pipeline grün ist."

| Model | Transcript |
|---|---|
| TinyASR | Wir mergen den Pull-Request, sobald die CD-Pipeline grün ist. |
| Whisper tiny | Wir mörchen den Polerequest, sobald die CREC die Pipeline koinnest. |
| Whisper base | Wir wünschen den Pull-Request, sobald die CDU-CDP-Plein-Konist. |
| Whisper small | Wir mögen den Pull-Request, sobald die CI-CD Pipeline grün ist. |
| Whisper large-v3-turbo | Wir merchen den Pull-Request, sobald die CI-CD-Pipeline grün ist. |

TinyASR keeps "mergen" but drops "CI" ("CD-Pipeline"). Whisper small turns "mergen" into "mögen".

**b2_03**, reference: "Nach der RAG-Evaluation besprechen wir die Ergebnisse im Sprint-Review."

| Model | Transcript |
|---|---|
| TinyASR | Nach der RAG-Evaluation besprechen wir die Ergebnisse im Sprint Review. |
| Whisper small | Nach der RG-Evaluation besprechen wir die Ergebnisse im Sprint-Review. |
| Whisper large-v3-turbo | Nach der RAG-Evaluation besprechen wir die Ergebnisse im Sprint Review. |

**b2_04**, reference: "Die neue Lösung muss DSGVO-konform sein, bevor wir sie bei Kunden ausrollen."

| Model | Transcript |
|---|---|
| TinyASR | Die neue Lösung muss DSG vorkonformen sein, bevor wir sie bei Kunden ausrollen. |
| Whisper tiny | Die neue Lösung muss die SK-Fokonform sein, bevor wir sie bei Kunden ausrollen. |
| Whisper base | Die neue Lösung muss DSG-Fo-Conform sein, bevor wir sie bei Kunden ausrollen. |
| Whisper small | Die neue Lösung muss DSG-FO-konform sein, bevor wir sie bei Kunden ausrollen. |
| Whisper large-v3-turbo | Die neue Lösung muss DSGVO-konform sein, bevor wir sie bei Kunden ausrollen. |

Only large-v3-turbo writes "DSGVO-konform" correctly here. On the author's own clean recording of a sentence with "DSGVO-konform" (leo_02), TinyASR gets it right (see `leo_clips.md`).

**b2_13**, reference: "Der Product Owner priorisiert die User Stories im Backlog, damit der Sprint-Scope realistisch bleibt."

| Model | Transcript |
|---|---|
| TinyASR | Der Product Ona priorisiert die User Stories im Butlook, damit der Sprint Scope realistisch bleibt. |
| Whisper small | Der Produkt unabriorisiert die User Stories im Backlog, damit der Sprint scope realistisch bleibt. |
| Whisper large-v3-turbo | Der Product Owner priorisiert die User Stories im Backlog, damit der Sprint-Scope realistisch bleibt. |

## Numbers and dates (block 3)

**b3_02**, reference: "Der Termin ist am 3. Januar 2027 um 08:45 Uhr."

| Model | Transcript |
|---|---|
| TinyASR | Der Termin ist am 3. Januar 2027 um 8:45 Uhr. |
| Whisper tiny | Der Termin ist am dritten Januar 27.28 Uhr um 8 Uhr 45 Uhr. |
| Whisper base | Der Termin ist am 3. Januar 2007 um 8 Uhr 45. |
| Whisper small | Der Termin ist am 3. Januar 2007 um 8.45 Uhr. |
| Whisper large-v3-turbo | Der Termin ist am 3. Januar 2027 um 8.45 Uhr. |

**b3_04**, reference: "Das Ticket 48291 geht an die Postleitzahl 91052 in Erlangen."

| Model | Transcript |
|---|---|
| TinyASR | Das Ticket 48291 geht an die Postleitzahl 91052 in Erlangen. |
| Whisper tiny | Das ticket 840.291 und 90 geht an die Postbleizei 9152 in Erlangen. |
| Whisper base | Das Ticket 48.291 geht an die Postleizahl 91052 in Erlangen. |
| Whisper small | Das Ticket 48291 geht an die Postleitzahl 91052 in Erlangen. |
| Whisper large-v3-turbo | Das Ticket 48.291 geht an die Postleitzahl 91052 in Erlangen. |

**b3_08**, reference: "Das Paket geht an die Hauptstraße 27 in 80331 München."

| Model | Transcript |
|---|---|
| TinyASR | Das Paket geht an die Hauptstraße 27 in 80331 München. |
| Whisper tiny | Das Paket geht an die Hauptstraße 7 und 20 in 8, 0, 3, 3, 1 München. |
| Whisper base | Das Paket geht an die Hauptstraße 27 in 8, 0331 München. |
| Whisper small | Das Paket geht an die Hauptstraße 27 in 80331 München. |
| Whisper large-v3-turbo | Das Paket geht an die Hauptstraße 27 in 8 0331 München. |

large-v3-turbo splits the postal code, which is why it misses "PLZ 80331" in the key-value check.

## Telephone degradation (block 4)

**b4_01**, reference: "Zu den beliebten Sportarten gehören Fußball, Basketball, Volleyball, Wasserball, Fechten, Rugby, Radfahren, Eishockey, Rollhockey und Formel-1-Motorsport."

| Model | Transcript |
|---|---|
| TinyASR | Zu den beliebten Sportarten gehören Speedball, Basketball, Wolleball, Wasserball, Technik, Radi, Radfahren, Eishockey, Solote und Formel 1 Motorsport. |
| Whisper tiny | Wir sind in der liebsten Sportpartelühe und die Pfeil... (repetition loop, shortened) |
| Whisper base | Für den beliebten Sport haben wir uns die Sprache, die Sprache, die Sprache, ... (repetition loop, shortened) |
| Whisper small | Für den beliebten Sport hatten wir ein Speedball, Basketball, Volleyball, Wasserball, 16°, Radfahren, 1 OK, Vollhockey und Formel 1 Motorsport. |
| Whisper large-v3-turbo | Für den beliebten Sportarten gehören Fußball, Basketball, Volleyball, Wasserball, Rechten, Radfahren, 1Hockey, Vollhockey und Formel 1 Motorsport. |

TinyASR stays stable but confuses single terms ("Speedball" instead of "Fußball"). Whisper tiny and base fall into repetition loops; base produced 121 words for 18 reference words.

**b4_10**, Whisper base repeats "Halsen," more than twenty times. See `repetition_loops.csv` for all clips where a transcript has more than 1.5 times as many words as the reference.

## Author's recording (blocks 5 and 6)

**leo_04**, clean, reference: "Die Rechnung über 14.350,80 Euro für Ticket 48291 geht an die Postleitzahl 91052 in Erlangen."

| Model | Transcript |
|---|---|
| TinyASR | Die Rechnung über 14350,80 € für Ticket 48291 geht dann die Postleitzahl 91052 in Erlangen. |
| Whisper tiny | Die Rechnung über 14.300-50 Euro 80 Cent für ticket 480 von 91 geht an die Posseizahl 91-952 näher langen. |
| Whisper base | Die Wechnung über 14.350 Euro 80 Cent für Ticket 480 von 91 geht an die Postleizahl 91.052 in Erlangen. |
| Whisper small | Die Rechnung über 14.350,80 Euro für Ticket 48291 geht an die Postleitzahl 91,052 in Erlangen. |
| Whisper large-v3-turbo | Die Rechnung über 14.350,80 Euro für Ticket 48291 geht an die Postleitzahl 91052 in Erlangen. |

**leo_04_tel**, telephone degradation, same reference.

| Model | Transcript |
|---|---|
| TinyASR | Die Rechnung über 14350 € nach System für Ticket 4891 geht dann die Postleitzahl 912 nochmal. |
| Whisper tiny | Ich bin über 15.99 Uhr, ich bin über 15.99 Uhr und ich bin über 15.99 Uhr und ich bin über 15.99 Uhr und ich bin über 15.99 Uhr. |
| Whisper small | Recht um über 14.350 Euro nach dem Stemm für Artifiz 4.8-Kolle ein. Es geht um die Prozesszahl 91,52 Euro. |
| Whisper large-v3-turbo | Die Rechnung über 14.350,80 Euro für Ticket 48291 steht an die Profilzahl 950.52 in Erleihen. |

With telephone degradation TinyASR loses the cents, the ticket number and the postal code. large-v3-turbo keeps amount and ticket but misses the postal code.

**leo_01_tel**, Whisper large-v3-turbo: "Die Muslim-Mengue-Request-North-Porten-Spins-Evonation wird bei der CI-CD-Pi-Pi-Pi-Pi-Pi-Pi-Pi-Pi-Pi-Pi-Pi-Pi-Pi." Even the largest model falls into a repetition loop on degraded audio.
