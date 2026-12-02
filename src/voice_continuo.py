"""Voz de corrido: genera TODO el guion en una sola toma de ElevenLabs (sin cortes ni pausas raras entre escenas)
y luego la parte por escena según los tiempos de cada palabra. Escribe voice.json compatible con timeline.py.
Usar con VO_GAP=0 y sin VO_TRIM para que el audio quede continuo.
Uso: VIDEO_BUILD=... VIDEO_SCRIPT=... python3 src/voice_continuo.py
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_eleven as V  # noqa: E402

BUILD = V.BUILD


def main():
    os.makedirs(BUILD, exist_ok=True)
    scenes = V.CFG["scenes"]
    full = " ".join(scenes)
    r = V.synth(99, full)
    words = r["words"]
    counts = [len(s.split()) for s in scenes]
    if len(words) != sum(counts):
        raise SystemExit(f"palabras {len(words)} != {sum(counts)}: revisá el mapa 'say'")
    out, k = [], 0
    cuts = [0.0]
    for i, n in enumerate(counts[:-1]):
        a = words[k + n - 1]["e"]
        b = words[k + n]["s"]
        cuts.append((a + b) / 2)
        k += n
    cuts.append(r["dur"])
    k = 0
    for i, (s, n) in enumerate(zip(scenes, counts)):
        t0, t1 = cuts[i], cuts[i + 1]
        path = os.path.join(BUILD, f"vo_{i:02d}.wav")
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", r["file"], "-ss", f"{t0:.4f}", "-to", f"{t1:.4f}",
                               "-ac", "1", "-ar", "44100", path])
        ws = [{"w": w["w"], "s": w["s"] - t0, "e": w["e"] - t0} for w in words[k:k + n]]
        out.append({"text": s, "file": path, "dur": t1 - t0, "words": ws})
        k += n
    json.dump(out, open(os.path.join(BUILD, "voice.json"), "w"), ensure_ascii=False, indent=1)
    for s in out:
        print(f"{s['dur']:.2f}s  {s['text']}")
    print("total", round(r["dur"], 2))


if __name__ == "__main__":
    main()
