"""Audio del video de los audífonos (Otto's): al inicio voz bajita y música "de bocina de celular"; en
"¡Mejor escuchala ASÍ!" entra la música navideña con cascabeles (ElevenLabs Music) a todo volumen, con golpe,
brillos y dings; el ruido de la ciudad se apaga en "aíslan el ruido".

Uso: VIDEO_BUILD=$PWD/ottos/build_audifonos VO_TRIM=0.15 VO_GAP=0.22 VO_TAIL=1.2 python3 ottos/src/audio_audifonos.py
"""
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "velto", "src"))
sys.path.insert(0, os.path.join(REPO, "otto_serie", "src"))
from audio_ep1 import A, timeline, SR, db, place  # noqa: E402
import audio_velto as AV  # noqa: E402
from audio_elixir import impact  # noqa: E402


def city_noise(dur, seed=5):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    x = A.lowpass(r.standard_normal(n), 900) * 0.4
    t = np.arange(n) / SR
    for i in range(6):  # bocinas y pasos lejanos
        p = int(r.random() * max(n - SR, 1))
        k = int(0.3 * SR)
        x[p:p + k] += np.sin(2 * np.pi * (380 + 120 * i) * t[:k]) * 0.12 * np.exp(-t[:k] * 4)
    return x


def main():
    vo, total = timeline.load()
    n = int(total * SR)
    st = lambda i: vo[i]["start"]  # noqa: E731
    w = lambda i, j: vo[i]["tokens"][min(j, len(vo[i]["tokens"]) - 1)]["s"]  # noqa: E731
    voice = np.zeros(n)
    for i, s in enumerate(vo):
        x = A.load_mp3(s["file"])
        if i == 0:  # al inicio: bajito y apagado
            x = A.lowpass(x, 3500) * db(-11)
        place(voice, x, s["vo_start"])
    voice /= np.abs(voice).max() + 1e-9
    voice *= db(-2.0)

    mus = A.load_mp3(os.path.join(timeline.BUILD, "music_el.mp3"))
    mus /= np.abs(mus).max() + 1e-9
    b = int(st(1) * SR)
    full = np.zeros(n)
    seg = mus[: n - b]
    full[b:b + len(seg)] = seg
    phone = A.highpass(A.lowpass(mus[:b], 2500), 700) * 0.35   # música de bocina de celular
    full[:b] = phone[:b]
    k = int(0.25 * SR)
    env = np.convolve(np.abs(voice), np.ones(k) / k, mode="same")
    duck = np.convolve(1 - 0.45 * np.clip(env / (env.max() * 0.35), 0, 1), np.ones(k) / k, mode="same")
    full *= duck * db(-12)
    f = int(0.6 * SR)
    full[-f:] *= np.linspace(1, 0, f)

    sfx = np.zeros(n)
    place(sfx, impact(), st(1) - 0.02, db(-6))
    place(sfx, A.whoosh(0.5, seed=3), st(1) - 0.3, db(-12))
    place(sfx, A.shimmer(1.6, seed=4), st(1) + 0.4, db(-11))
    for i in range(2, len(vo)):
        place(sfx, A.whoosh(0.35, seed=20 + i), st(i) - 0.08, db(-17))
    place(sfx, A.shimmer(1.2, seed=5), w(2, 1), db(-14))
    place(sfx, AV.ding(), w(3, 1), db(-12))
    for j in range(8):
        place(sfx, AV.ding() * 0.4, w(3, 1) + 0.08 * j, db(-24))
    place(sfx, AV.ding(), w(3, 6), db(-12))
    place(sfx, AV.ding(), w(4, 3), db(-12))
    place(sfx, AV.ding(), w(4, 7), db(-12))
    # ruido de la ciudad que se apaga al "aislar"
    cs, ce = st(3), w(4, 12)
    cn = city_noise(ce - cs + 0.1)
    env_c = np.ones(len(cn))
    fo = int((ce - w(4, 9)) * SR)
    env_c[-fo:] = np.linspace(1, 0, fo)
    place(sfx, cn * env_c, cs, db(-20))
    place(sfx, impact(), w(5, 5) - 0.03, db(-8))                    # ¡MÁXIMO!
    place(sfx, A.shimmer(1.6, seed=9), w(5, 6), db(-11))
    sfx = A.reverb(sfx, 1.0, 0.12, seed=9)

    bed = full + sfx
    d = int(0.012 * SR)
    out = np.stack([voice + bed, voice + np.concatenate([np.zeros(d), bed[:-d]])], 1)
    out /= max(1.0, np.abs(out).max() / db(-1))
    raw = os.path.join(timeline.BUILD, "audio_raw.wav")
    with wave.open(raw, "wb") as fh:
        fh.setnchannels(2)
        fh.setsampwidth(2)
        fh.setframerate(SR)
        fh.writeframes((np.clip(out, -1, 1) * 32767).astype("<i2").tobytes())
    dst = os.path.join(timeline.BUILD, "audio.wav")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", "acompressor=threshold=-20dB:ratio=2.5:attack=10:release=150,loudnorm=I=-14:TP=-1.5:LRA=11,volume=-6dB:enable='lt(t,%.2f)'" % (st(1) - 0.03),
                           "-ar", str(SR), dst])
    print(dst, f"{total:.2f}s")


if __name__ == "__main__":
    main()
