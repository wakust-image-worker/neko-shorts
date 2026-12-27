# 台本の書き方

`scripts/<日付>-<英語の短い名前>.json` に書く。見本は `scripts/sample-*.json`。

## 何を作るか
猫好きが「わかる!」「うちの子もそう!」と言いたくなる動画。25〜40秒。
- **最初の1文(2秒)で引きつける。** 疑問、意外な事実、あるあるの瞬間から始める。あいさつや前置きはしない。
- 1本につき言いたいことは1つ。1文は30文字くらいまで。オチか、ほろっとする一言を入れる。
- 最後は見た人が答えたくなる質問、または最初に戻りたくなるオチ。毎回同じ締めにしない。
- **毎日の3本は型も猫も背景も音楽も変える。** 似た動画の量産はYouTubeの収益化で不利になる。
  型の例: 猫あるある劇場 / しぐさの意味 / ランキング / 猫の一日 / 猫vs飼い主の会話劇 / 猫語翻訳 / 季節ネタ / 多頭飼いコント / クイズ / 毛柄の豆知識 / 猫の歴史やことわざ / ほっこり・泣ける話
- 過去の `scripts/` のタイトルと内容を見て、同じネタを避ける。
- **事実は正しく。** しぐさの意味など諸説あるものは「〜と言われています」。自信がない話は使わない。
  病気、薬、食べてよい物など健康に関わる話題は避ける。猫が苦しむ、いじめられる話も書かない。
- 実在の作品・キャラクター・歌詞・他人の動画のまねはしない。

## 形
```
slug(英数字と-_) title(40文字くらい+絵文字1つ+ #shorts) strip(上の帯。12文字くらい) description hashtags(5個) bgm scenes[]
scene: bg, camera, cats[], props[], lines[]
cat:   id, coat, pose, expr, x(540が中央), y(足元。標準1400), scale, flip(左右反転), action, enter, voice
line:  who(narrator / soft / 猫のid), text, yomi, set, fx, sfx, camera, focus, pause
prop:  type, x, y, scale, rot, flip, layer(back/front), text(clock,sign用), at_line, until_line, anim, anim_line, dx
```
- `text` の `*強調*` は黄色になる(前後どちらかに1か所まで)。猫がしゃべると吹き出しになる。
- 読み間違いは `yomi` にひらがなで書いて直す(字幕は `text` のまま)。
- `set` でその行から猫の状態を変える: `{"chai":{"expr":"happy","pose":"loaf","x":700,"move":1.2}}`。`move`=移動の秒数。1行ごとに何かを動かすと飽きない。
- `at_line` / `until_line` / `anim_line` は、その場面の何行目(0から)で出す・消す・動かすか。

| 項目 | 使える値 |
|---|---|
| coat | chatora sabatora kijitora kuro shiro mike hachiware siamese gray cream |
| pose | sit wave groom loaf knead walk run jump stretch sleep stand belly peek box pounce(お尻ふりふり) swat(猫パンチ) shakeoff(ぶるぶる) dance hang(ぶら下がる) climb(よじ登る) roll(転がる) tub(泡風呂で大暴れ) hide(毛布にもぐる) |
| expr | normal happy smile sleepy sleep surprised angry jito smug love sad sparkle yawn wink hungry |
| action | none bounce shake sway spin float tremble nod |
| enter | none left right up down pop |
| voice | cat(ずんだもん) cat2(四国めたん・ツン) soft(四国めたん・あまい) narrator(春日部つむぎ) |
| bg | living_day living_night bedroom kitchen window_rain window_sunset window_day garden kotatsu christmas / 外: meadow autumn snow beach forest rooftop alley camp space / 中: attic bathroom laundry library office cafe barn hallway sunroom playroom underbed / 無地: pop_yellow pop_pink pop_blue pop_green pop_purple |
| roam(猫の動き回り) | none laps(左右に往復) zigzag hops(跳ね回る) circle bob(出たり隠れたり) dash(画面を突っ切る) up(登っていく) |
| air(場面に舞うもの) | leaves snow petals fireflies bubbles speed(疾走の線) rain |
| prop | bowl empty_bowl fish churu yarn mouse cup laptop phone clock kotatsu cushion box tower plant gift hand pethand sign duck ball butterfly bird tissue books leafpile suitcase snowman wand puddle sofa trunk |
| prop anim | none bounce fall roll slide_l slide_r float pet pop shake drop |
| fx | heart sparkle zzz note question exclaim sweat angry dust focus confetti purr dots splash(水しぶき) dizzy |
| sfx | pop boing whoosh chime thud crash dun drumroll purr meow mew meow_low splash patter(駆け足) bubble bird wind creak |
| camera(場面) | zoom_in zoom_out pan_l pan_r still |
| camera(行) | punch shake close wide |
| bgm | cheerful lofi gentle mystery chase |

## 景色と動きの多様性(2026-12-28 にユーザーが強く希望。最優先)
「床や壁の模様が同じ。芝生で駆け回る、屋根裏で隠れる、お風呂で暴れるなど、動きや景色を豊富に」という要望。`make.py check` が使い回しを止める。
- 1本に場所を3種類以上。無地(pop_)は1場面まで。直近6本のうち2本で使った場所は使わない。3本のうち1本以上は外が舞台。
- 部屋(living_ bedroom kitchen window_ hallway bathroom)の壁・床・家具は台本の `"style": 番号` で変わる(0〜39)。直近3本と違う番号にする。場面ごとの `style` も書ける。
- 1本に大きな動きを2つ以上。座って話すだけの場面を続けない。
- 走る場面: 場面に `"scroll": 1300, "camera": "still"` + 猫 `run`。景色が流れる(meadow autumn snow beach forest hallway だけ)。`"air": "speed"` で勢いが出る。
- 画面の中を走る: 猫に `"roam": "laps"`。向きは自動。`hang` と `climb` は y=つかまる所(上端。600〜700)。
- `tub` は湯船ごと描く(y=1450, scale 1.15)。`trunk` に隠れる: 猫 peek y=1215 scale 1.1、trunk y=1540 scale 1.15。
- 物語の中で場所を移す(例: 風呂→廊下→屋根裏→芝生)と、自然に景色が変わる。見本: `20261229-bath-escape-en.json`。

## 置き方の目安
- 猫の頭が y=600 より上に行くと字幕に重なる。高さの目安(scale 1): sit 600 / stand 650 / loaf 450 / box 510 / sleep 330。
  1匹なら sit は 1.1〜1.2、loaf は 1.2〜1.4、stand は 1.05 まで。2匹なら 0.85 で x=300 と 790。
- 小物は猫と重ねない。画面の下400pxと右端はYouTubeのボタンで隠れるので大事な物を置かない。
- `peek` は y がふちの位置。前に物を置く(こたつ: 猫 y=1215、kotatsu y=1440)。
- `tower` の上段は scale .85・y=1420 で 猫 x=468 y=965 scale .8。
- なでる手: `{"type":"pethand","x":640,"y":(頭のてっぺん),"anim":"pet"}`

## 仕上げの確認
1. `python3 make.py check` … 間違いと、カタカナの読みを確認。
2. `python3 make.py render` … `out/<slug>/check.jpg` を必ず目で見る。字幕と顔の重なり、はみ出し、表情とせりふの食い違いがあれば直して作り直す。

## 英語の台本(現在の標準)
見本は `scripts/20261226-slow-blink-en.json`。`"lang": "en"` で声(Kokoro)、書体、クレジット、擬音が英語用に変わる。日本語が残っていると検査で止まる。
- 直訳しない。英語圏の猫好きが普段使う短い話し言葉で書く。1文は12語くらいまで、字幕は3行まで。全体で60〜80語。
- 諸説ある話は "is often seen as" "is thought to" のように書く。日本だけの話題(こたつ等)は、海外の人にも通じる一言を添える。
- title は50文字くらい+絵文字1つ+ #shorts。hashtags は #cat #cats #catlovers #shorts などから5個。strip は22文字くらいまで。
- voice: narrator(落ち着いた女性) soft(やわらかい女性) cat(高めの男の子) cat2(高めの女の子)。`yomi` には読ませたい英語のつづりを書く。
- 看板(sign)などの text も英語にする。
