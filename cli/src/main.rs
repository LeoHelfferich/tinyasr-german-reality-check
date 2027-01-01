// Usage: tinyasr-cli <model.tzf.gz> <vad.onnx.gz> <lang> <threads> <beam> <wav16k_mono...>
// Prints one JSON line per file: {"file":..., "text":..., "infer_s":..., "audio_s":...}
use std::time::Instant;
use tinyasr::{Models, Transcription, DEFAULT_BEAM};

fn read_wav(path: &str) -> (Vec<f32>, u32, u16, u16) {
    let b = std::fs::read(path).expect("read wav");
    assert_eq!(&b[0..4], b"RIFF");
    let mut pos = 12;
    let (mut fmt, mut ch, mut sr, mut bits) = (0u16, 0u16, 0u32, 0u16);
    let mut data: Option<&[u8]> = None;
    while pos + 8 <= b.len() {
        let id = &b[pos..pos + 4];
        let len = u32::from_le_bytes(b[pos + 4..pos + 8].try_into().unwrap()) as usize;
        let body = &b[pos + 8..(pos + 8 + len).min(b.len())];
        if id == b"fmt " {
            fmt = u16::from_le_bytes(body[0..2].try_into().unwrap());
            ch = u16::from_le_bytes(body[2..4].try_into().unwrap());
            sr = u32::from_le_bytes(body[4..8].try_into().unwrap());
            bits = u16::from_le_bytes(body[14..16].try_into().unwrap());
        } else if id == b"data" {
            data = Some(body);
        }
        pos += 8 + len + (len & 1);
    }
    let d = data.expect("no data chunk");
    let pcm: Vec<f32> = match (fmt, bits) {
        (1, 16) => d.chunks_exact(2).map(|c| i16::from_le_bytes([c[0], c[1]]) as f32 / 32768.0).collect(),
        (3, 32) => d.chunks_exact(4).map(|c| f32::from_le_bytes([c[0], c[1], c[2], c[3]])).collect(),
        _ => panic!("unsupported wav format {} bits {}", fmt, bits),
    };
    (pcm, sr, ch, bits)
}

fn esc(s: &str) -> String {
    let mut o = String::new();
    for c in s.chars() {
        match c {
            '"' => o.push_str("\""),
            '\\' => o.push_str("\\\\"),
            '\n' => o.push_str("\\n"),
            c if (c as u32) < 0x20 => o.push(' '),
            c => o.push(c),
        }
    }
    o
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let mut m = Models::load_file(&a[1], &a[2]).expect("load model");
    let lang = a[3].clone();
    let threads: usize = a[4].parse().unwrap();
    let beam: usize = if a[5] == "default" { DEFAULT_BEAM } else { a[5].parse().unwrap() };
    m.set_threads(threads);
    eprintln!("langs={:?} threads={} beam={}", m.langs(), threads, beam);
    for path in &a[6..] {
        let (pcm, sr, ch, _bits) = read_wav(path);
        assert_eq!(sr, 16000, "expected 16 kHz");
        assert_eq!(ch, 1, "expected mono");
        let t0 = Instant::now();
        let mut t = Transcription::new(&m, &lang, beam).expect("transcription");
        t.push(&pcm);
        t.finish();
        let mut words: Vec<String> = Vec::new();
        for piece in &mut t {
            for w in piece {
                if w.join && !words.is_empty() {
                    let last = words.last_mut().unwrap();
                    last.push_str(&w.text);
                } else {
                    words.push(w.text);
                }
            }
        }
        let dt = t0.elapsed().as_secs_f64();
        let text = words.join(" ");
        println!("{{\"file\":\"{}\",\"text\":\"{}\",\"infer_s\":{:.4},\"audio_s\":{:.4}}}", esc(path), esc(&text), dt, pcm.len() as f64 / 16000.0);
    }
}
