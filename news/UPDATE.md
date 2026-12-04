# タテ読みニュース — 毎日の更新手順

毎朝の定期実行タスクは、この手順に従ってページを更新する。手で更新するときも同じ手順でよい。

- 公開先アーティファクトの slug: `6bfebe7a-2a20-40ca-aea6-84704d81a24f`
  （https://claude.ai/artifact/ELUH3hZ3eha3y8isLeyqWE）
- ブランチ: `claude/vertical-news-scroll-site-698i7m`
- 変更するのは `news/news.json` と `news/img/` だけ。`index.html` は変えない。

## 1. ニュースを集める

- WebSearch で当日（日本時間）のニュースを調べる。目安として「ニュース 2026年12月5日」のような日本語の検索と、"top news December 5 2026" のような英語の検索を、同じターンでまとめて送る。
- 国内・世界・経済・テック・気候・カルチャーから、合わせて12〜15本選ぶ。同じ話題の重複は避ける。
- 確認できなかったことは書かない。一次情報で確かめていない内容は「〜と報じられています」のように書く。
- 人の死や事件・事故は事実だけを淡々と書く。訃報は `cat: "obit"` にする。

## 2. news.json を書き直す

前日分は残さず、まるごと置き換える。形式:

```json
{
 "date": "2026-12-05",
 "label": "12月5日（土）",
 "items": [
  {
   "id": "boj",                     // 英小文字とハイフン。その日のなかで一意
   "cat": "economy",                // japan / world / economy / tech / climate / culture / obit
   "title": "見出し（30字前後）",
   "summary": "要約。2〜3文、120字前後",
   "point": "なぜ大事か、を1文で",
   "source": "出典の媒体名",
   "url": "https://出典記事のURL",
   "photo_query": "Bank of Japan head office",  // 任意。下の写真のルールを参照
   "photo_alt": "日本銀行本店"                     // 任意。写真の説明
  }
 ]
}
```

曜日は計算で確かめること（日付だけの文字列は UTC として解釈されるので、日本時間で考える）。

### 写真のルール

- 写真は Wikimedia Commons の自由ライセンスの「資料写真」に限る。報道機関の写真は使わない。
- `photo_query` には建物・場所・物の英語名を書く（例: "New York Stock Exchange", "Brussels NATO headquarters", "semiconductor wafer"）。
- 人物の写真は使わない。訃報（obit）と、人が主題で建物や物に置き換えられないニュースには `photo_query` を付けない。付けなかったカードには分野ごとのイラストが出る。

## 3. 写真を取ってくる

```sh
cd /home/user/following-only   # リポジトリのルート
python3 -I news/tools/photos.py news
```

- `photo_query` のある項目ごとに写真を探し、`news/img/<id>.jpg` に保存して `photo` 欄（credit / license / page / alt）を書き込む。もう使われていない画像は消す。
- Wikimedia はよく HTTP 429 を返す。スクリプトは待って再試行するので、終わるまで10分以上かかることがある。2分を超えるならバックグラウンドで実行して、終わるのを待つ。
- 写真が取れなかった項目はイラストのまま。それで問題ない。

## 4. 確かめる

```sh
python3 -I -c "import json;d=json.load(open('news/news.json'));print(len(d['items']),'items',sum('photo' in i for i in d['items']),'photos')"
```

12本以上あり、どの項目にも id / cat / title / summary / source / url が入っていればよい。

## 5. 公開する

- アーティファクトのツールで、slug `6bfebe7a-2a20-40ca-aea6-84704d81a24f` の既存ページを更新する。新しいページは作らない。
- `publish_files` がある場合：`get_artifact` で現在の version を取り、`mode: "replace"` で `news/index.html`（as `index.html`）、`news/news.json`（as `news.json`）、`news/img/` の全ファイル（as `img/<name>.jpg`）を送る。read が owner 以外なら `shared_live` にその値を渡す。
- `publish_files` が無く `Artifact` ツールしか無い場合：まず公開中の版を読んでから、同じファイル一式を送り、前日の画像は削除する。
- 自動実行（定期タスク）のときは、コミットも push もしない。ページの公開がゴールで、リポジトリはコードの置き場所として使う。

## 6. 手で更新したとき

push できる環境なら、記録として残してよい:

```sh
git add news && git commit -m "News update for 2026-12-05" && git push -u origin claude/vertical-news-scroll-site-698i7m
```
