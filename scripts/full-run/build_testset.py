import json, soundfile as sf
ts = []
for o in json.load(open('results/full-run/fleurs_selection.json')):
    if o['block']=='1_hochdeutsch': ts.append(o)
tts = {m['id']: m for m in json.load(open('results/full-run/tts_meta.json'))}
for i in range(1,15):
    m = tts[f'b2_{i:02d}']; ts.append({'id': m['id'], 'block':'2_denglisch', 'source':'edge-tts', 'voice': m['voice'], 'ref': m['ref']})
for i in range(1,15):
    m = tts[f'b3_{i:02d}']; ts.append({'id': m['id'], 'block':'3_zahlen', 'source':'edge-tts', 'voice': m['voice'], 'ref': m['ref']})
for o in json.load(open('results/full-run/fleurs_selection.json')):
    if o['block']=='4_telefon': ts.append(o)
leo_ref = [
 "Wir müssen den Pull Request noch vor dem Sprint-Review mergen, sobald die CI/CD-Pipeline auf Staging grün ist.",
 "Für die RAG-Evaluation testen wir zwei Embedding-Modelle im Kubernetes-Cluster, aber die Lösung muss komplett DSGVO-konform bleiben.",
 "Im nächsten Release ziehen wir das Feature-Flag hoch und schauen im Monitoring, ob die Latenz bei Spitzenlast stabil bleibt.",
 "Die Rechnung über 14.350,80 Euro für Ticket 48291 geht an die Postleitzahl 91052 in Erlangen.",
 "Am 3. Januar 2027 um 08:45 Uhr spielen wir Version 3.14.2 ein, das Ziel sind 99,95 Prozent Verfügbarkeit.",
 "Hey, kurzes Update: Das Develop Deployment lief eben durch, aber beim Login hängt noch ein Timeout, ich schaue mir gleich die Logs an.",
]
for i in range(1,7):
    ts.append({'id': f'leo_{i:02d}', 'block':'5_leo_sauber', 'source':'leo-sprachmemo', 'ref': leo_ref[i-1]})
for i in range(1,7):
    ts.append({'id': f'leo_{i:02d}_tel', 'block':'6_leo_telefon', 'source':'leo-sprachmemo+ffmpeg', 'ref': leo_ref[i-1]})
assert len(ts)==80
tot=0
for t in ts:
    info = sf.info(f"audio/full-run/{t['id']}.wav")
    assert info.samplerate==16000 and info.channels==1, (t['id'], info)
    t['dur'] = round(info.duration,2); tot += info.duration
json.dump(ts, open('results/full-run/testset.json','w'), ensure_ascii=False, indent=1)
print(len(ts), 'total audio s', round(tot,1))
