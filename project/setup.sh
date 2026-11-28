#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
pip install --break-system-packages -q pycairo pillow numpy piper-tts
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
if [ ! -f tts/en-us-ryan-high.onnx ]; then
  curl -sSL -o /tmp/voice.tar.gz https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en-us-ryan-high.tar.gz
  tar xzf /tmp/voice.tar.gz -C tts
fi
fc-list | grep -qi poppins || echo "WARNING: Poppins font missing (text falls back to default font)"
fc-list | grep -qi NotoColorEmoji || echo "WARNING: Noto Color Emoji missing (only needed to make NEW emoji PNGs)"
echo "setup done"
