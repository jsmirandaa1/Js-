#!/usr/bin/env bash
# Voz do canal "Por Que o Brasil?" (Piper pt_BR faber). Uso: tools/tts_piper.sh texto.txt pasta_saida
# Gera voz.wav -> voz.mp3 (masterizada) -> voz_words.json (Whisper, via tools/asr.py)
set -e; TXT=$1; OUTD=${2:-work/pqbr}; mkdir -p "$OUTD" work/voices
M=work/voices/pt_BR-faber-medium.onnx
B=https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR/faber/medium
[ -f $M ] || { curl -sL -o $M $B/pt_BR-faber-medium.onnx; curl -sL -o $M.json $B/pt_BR-faber-medium.onnx.json; }
python3 -m piper -m $M --length-scale 0.93 --sentence-silence 0.28 -f "$OUTD/voz.wav" < "$TXT"
ffmpeg -y -loglevel error -i "$OUTD/voz.wav" -af "highpass=f=70,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.5:g=2,loudnorm=I=-16:TP=-1.5" -ar 44100 -b:a 192k "$OUTD/voz.mp3"
HF_HUB_DISABLE_XET=1 python3 "$(dirname "$0")/asr.py" "$OUTD/voz.mp3"
