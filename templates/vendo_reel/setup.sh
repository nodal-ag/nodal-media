#!/usr/bin/env bash
# One-time setup in a fresh session: python libs, brand fonts, Kokoro voice model.
set -e
pip install --break-system-packages -q pycairo brotli fonttools numpy pillow kokoro-onnx soundfile
mkdir -p /home/claude/fontsrc ~/.fonts /home/claude/tts
cd /home/claude/fontsrc
[ -d fontsource-outfit-* ] || { npm pack @fontsource/outfit @fontsource/plus-jakarta-sans >/dev/null; for f in *.tgz; do d=${f%.tgz}; mkdir -p $d && tar xzf $f -C $d; done; }
python3 - <<'PY'
from fontTools.ttLib import TTFont
import glob, os
for fam, ws in {"outfit": ["100", "600", "700"], "plus-jakarta-sans": ["600", "700"]}.items():
    for w in ws:
        src = glob.glob(f"/home/claude/fontsrc/fontsource-{fam}-*/package/files/{fam}-latin-{w}-normal.woff2")[0]
        f = TTFont(src); f.flavor = None; f.save(os.path.expanduser(f"~/.fonts/{fam}-{w}.ttf"))
PY
fc-cache -f >/dev/null
cd /home/claude/tts
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -f $f ] || curl -sSfL -o $f "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"; done
echo "setup ok"
