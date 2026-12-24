# neko-shorts
猫のイラストが動く、ナレーション付きショート動画を台本(JSON)から作る。

    ./setup.sh
    python3 make.py check  scripts/xxx.json
    python3 make.py render scripts/xxx.json
    ./publish.sh out/xxx/xxx.mp4

イラスト・音楽・効果音はすべてコードで生成したオリジナル。声は VOICEVOX(概要欄のクレジット必須。`meta.json` に自動で入る)。字幕の書体は Mochiy Pop One (OFL)。
台本の書き方は [SCRIPT_GUIDE.md](SCRIPT_GUIDE.md)。
