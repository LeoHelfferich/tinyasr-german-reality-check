# Blocks 5 and 6: reference sentences

Blocks 5/6 use six sentences spoken by the author; the audio is not published.
The clip IDs `leo_01`..`leo_06` are block 5 (clean recording). The same clips with the
telephone degradation of block 4 are block 6 (`leo_01_tel`..`leo_06_tel`).
Model transcripts for all twelve clips are in `transcripts.csv`.

| Clip | Reference |
|---|---|
| leo_01 | Wir müssen den Pull Request noch vor dem Sprint-Review mergen, sobald die CI/CD-Pipeline auf Staging grün ist. |
| leo_02 | Für die RAG-Evaluation testen wir zwei Embedding-Modelle im Kubernetes-Cluster, aber die Lösung muss komplett DSGVO-konform bleiben. |
| leo_03 | Im nächsten Release ziehen wir das Feature-Flag hoch und schauen im Monitoring, ob die Latenz bei Spitzenlast stabil bleibt. |
| leo_04 | Die Rechnung über 14.350,80 Euro für Ticket 48291 geht an die Postleitzahl 91052 in Erlangen. |
| leo_05 | Am 3. Januar 2027 um 08:45 Uhr spielen wir Version 3.14.2 ein, das Ziel sind 99,95 Prozent Verfügbarkeit. |
| leo_06 | Hey, kurzes Update: Das Develop Deployment lief eben durch, aber beim Login hängt noch ein Timeout, ich schaue mir gleich die Logs an. |

Sentence 6 differs from the sentence as written beforehand: an extra word ("Develop") is
audible before "Deployment" in the recording, so the reference was set to what was spoken.
Cut points of the six clips within the original recording are in `author_cuts.json`.
