# 毎日の作業手順(翌日分の3本を作って予約する)

1. `./setup.sh`。最新の main を取り込む。
2. `scripts/` の過去の台本(題名・型・猫・背景・bgm)を見て、重ならない企画を3つ決める。`SCRIPT_GUIDE.md` に従い、
   `scripts/<公開日YYYYMMDD>-<名前>.json` を3本書く。3本は型・主役の猫・bgm を変える。見本の `sample-*` は投稿しない。
3. `python3 make.py check` で読みを直し、`render` して `out/<slug>/check.jpg` を3本とも目で見て直す。
4. `./publish.sh` で公開URLを得る。台本を main にコミットして push する。
5. Buffer(組織 My organization / YouTube「猫の気持ちを理解したい」)に予約する。IDは list_channels で確かめる。
   - 先に予約済みの投稿を list_posts で見て、同じ日時の二重予約をしない。
   - `upload_asset` に url → `create_post`: schedulingType=automatic, mode=customScheduled, dueAt=公開日の 07:00 / 12:00 / 20:00 (+09:00)
   - text = `out/<slug>/meta.json` の description(VOICEVOXのクレジットを消さない)
   - metadata.youtube: type=short, title=meta.json の title, categoryId=15, privacy=public, madeForKids=false, isAiGenerated=true
6. 前日の投稿に status=error がないか確かめ、あれば理由を報告する。
7. 3本の題名と公開時刻を短く報告する。作れなかった本数があれば、そのまま正直に伝える。

守ること: 無料プランの範囲だけで使う(予約は同時に10本まで)。購入や有料化はしない。操作回数を節約し、同じ失敗のくり返しは2回まで。投稿先は上のチャンネルだけ。
