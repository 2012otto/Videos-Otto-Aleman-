#!/usr/bin/env bash
# Otto's — Audífonos ArgomTech Ultimate Sound Live: "Que esta Navidad suene al MÁXIMO". Voz David + música ElevenLabs.
set -e
cd "$(dirname "$0")/.."
export VIDEO_BUILD="$PWD/ottos/build_audifonos" VO_TRIM=0.15 VO_GAP=0.22 VO_TAIL=1.2
[ -f ottos/build_audifonos/voice.json ] || VIDEO_SCRIPT=ottos/guion_audifonos.json python3 src/voice_eleven.py
[ -f ottos/build_audifonos/music_el.mp3 ] || curl -s -o ottos/build_audifonos/music_el.mp3 -X POST \
  "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192" -H "xi-api-key: proxy-injected" -H "Content-Type: application/json" \
  -d '{"prompt":"Upbeat modern Christmas pop instrumental for a 20 second tech headphone commercial. Bright sleigh bells (jingle bells) throughout, punchy kick and claps, deep bass, sparkling glockenspiel and synth plucks, festive and energetic, 120 BPM. Starts immediately on the downbeat, no vocals, clean ending with a final bell hit.","music_length_ms":22000,"force_instrumental":true}'
python3 ottos/src/audio_audifonos.py
python3 ottos/src/render_audifonos.py --out ottos/build_audifonos/video_mudo.mp4
ffmpeg -v error -y -i ottos/build_audifonos/video_mudo.mp4 -i ottos/build_audifonos/audio.wav -map 0:v -map 1:a -c:v copy \
  -c:a aac -b:a 192k -shortest -movflags +faststart ottos/output/Ottos_AudifonosArgomTech_Navidad.mp4
python3 -c "import sys; sys.path.insert(0,'src'); import timeline; vo,_=timeline.load(); timeline.write_srt('ottos/output/Ottos_AudifonosArgomTech_Navidad.srt', timeline.phrases(vo))"
