#!/usr/bin/env bash
# 必要な部品(音声合成・フォント・Pythonライブラリ)を用意する。何度実行してもよい。
set -euo pipefail
cd "$(dirname "$0")"
V=vendor; mkdir -p "$V"
GH=https://github.com
get(){ # url out
  [ -s "$2" ] && return 0
  echo "download: $(basename "$2")"
  curl -fsSL --retry 4 --retry-delay 3 -o "$2.part" "$1" && mv "$2.part" "$2"
}
WHL=voicevox_core-0.16.4-cp310-abi3-manylinux_2_34_x86_64.whl
get $GH/VOICEVOX/voicevox_core/releases/download/0.16.4/$WHL $V/$WHL
get $GH/VOICEVOX/voicevox_vvm/releases/download/0.16.3/0.vvm $V/0.vvm
get $GH/VOICEVOX/onnxruntime-builder/releases/download/voicevox_onnxruntime-1.17.3/voicevox_onnxruntime-linux-x64-1.17.3.tgz $V/ort.tgz
get $GH/r9y9/open_jtalk/releases/download/v1.11.1/open_jtalk_dic_utf_8-1.11.tar.gz $V/dic.tgz
get https://raw.githubusercontent.com/google/fonts/main/ofl/mochiypopone/MochiyPopOne-Regular.ttf $V/caption.ttf
# 英語用の声と書体
mkdir -p $V/kokoro
get $GH/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx $V/kokoro/model.onnx
get $GH/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin $V/kokoro/voices.bin
get https://raw.githubusercontent.com/google/fonts/main/ofl/lilitaone/LilitaOne-Regular.ttf $V/caption_en.ttf
[ -d $V/ort ] || { mkdir -p $V/ort && tar xzf $V/ort.tgz -C $V/ort --strip-components=1; }
[ -d $V/dic ] || { mkdir -p $V/dic && tar xzf $V/dic.tgz -C $V/dic --strip-components=1; }
python3 -m pip install -q --root-user-action=ignore -r requirements.txt "$V/$WHL"
command -v ffmpeg >/dev/null || { apt-get update -qq && apt-get install -y -qq ffmpeg; }
python3 -c "import skia" 2>/dev/null || { apt-get update -qq || true; apt-get install -y -qq libegl1 libgl1 libgles2 libfontconfig1 >/dev/null; }
python3 -c "import skia"
echo "setup ok"
