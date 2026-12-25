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

## 言語: 英語(2026-12-25 にユーザーが「全て英語での作成に変更」を希望)
2026-12-26 公開分から、題名・字幕・ナレーション・概要欄・ハッシュタグを全部英語にする。台本に `"lang": "en"` を必ず書く。
ユーザーへの報告は日本語で行い、英語の題名には日本語訳を添える。日本語の台本はもう投稿しない(ネタを英語で作り直すのはよい)。

## 本数(ここが上の記述より優先)
ユーザーがBufferの2週間トライアルを 2026-12-25 に開始。希望は1日10本だが、Bufferがトライアル中に受け付けたのは1日3本まで
(4本目は "maximum number of posts YouTube allows in a day (3)" で拒否)。そのため上限いっぱいの3本で進める。

| 公開日 | 本数 | 公開時刻(日本時間) |
|---|---|---|
| 2026-12-26 〜 2027-01-07 | 3本 | 07:00 12:00 20:00 |
| 2027-01-08 以降 | 1本 | 20:00(無料プランの上限が24時間に1本のため) |

- 先に `STOCK.md` の在庫を使い、足りない分だけ新しく作る。
- ユーザーが上限が増えたと伝えたら、まず予約で確かめてから、最大10本まで増やす。そのときも似た台本の量産はせず、良い案が足りなければ減らす。
- トライアル終了後の日付に、3本体制の予約を入れない。
- 2027-01-06 の晩の報告で、トライアルがもうすぐ終わること、続けないなら解約が必要かもしれないことを伝える。

## 投稿の上限に当たったら
- Bufferの1日の上限や YouTube の `uploadLimitExceeded` で失敗したら、上限を避ける小細工(別アカウントなど)はせず、
  入る本数だけ予約して翌日以降の本数も下げ、ユーザーに報告する。
- 未投稿の動画は `STOCK.md` に書き、次の日に優先して使う。更新したら main に push する。

## 反応を見る
- 週に2回ほど get_aggregated_post_metrics や list_posts(includeMetrics)で伸びた動画を調べ、次の企画に生かす。
