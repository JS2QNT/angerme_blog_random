# アンジュルムのブログ全記事を取得して index.html（ランダム転送ページ）を作り直す
import json, sys, time, urllib.request, concurrent.futures as cf

BLOGS = [("angerme-new", 900), ("angerme-ss-shin", 480)]  # (ブログID, 読むページ数の上限)
UA = "Mozilla/5.0 (angerme random link updater)"
dec = json.JSONDecoder()

def fetch(blog, n):
    url = f"https://ameblo.jp/{blog}/" + ("entrylist.html" if n == 1 else f"entrylist-{n}.html")
    for attempt in range(4):
        try:
            s = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30).read().decode("utf-8")
            i = s.find("window.INIT_DATA")
            if i < 0:
                return []
            d, _ = dec.raw_decode(s[s.find("=", i) + 1:].lstrip())
            em = d.get("entryState", {}).get("entryMap", {})
            time.sleep(0.3)
            return [e["entry_id"] for e in em.values() if e.get("publish_flg") in (None, "open")]
        except Exception:
            time.sleep(2 + attempt * 3)
    return None

ids = []
for blog, maxpage in BLOGS:
    got, failed, empty_run = set(), [], 0
    with cf.ThreadPoolExecutor(4) as ex:
        for n, rows in zip(range(1, maxpage + 1), ex.map(lambda n: fetch(blog, n), range(1, maxpage + 1))):
            if rows is None:
                failed.append(n)
            else:
                got.update(rows)
    print(blog, len(got), "failed pages:", failed)
    if failed:
        sys.exit(f"{blog}: 取得に失敗したページがあるので更新しません")
    ids.append(sorted(got, reverse=True))

if len(ids[0]) < 14000 or len(ids[1]) < 9000:
    sys.exit("件数が少なすぎるので更新しません")

html = f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><title>アンジュルムのブログのどこかへ</title><meta name="robots" content="noindex"></head>
<body><p>アンジュルムのブログのどこかへ移動中…</p>
<script>
// GitHub Actions が自動で作るファイルです（{time.strftime('%Y-%m-%d')} 更新）
const B=["angerme-new","angerme-ss-shin"];
const N={json.dumps(ids[0], separators=(',', ':'))};
const O={json.dumps(ids[1], separators=(',', ':'))};
const k=Math.floor(Math.random()*(N.length+O.length));
location.replace(k<N.length?"https://ameblo.jp/"+B[0]+"/entry-"+N[k]+".html":"https://ameblo.jp/"+B[1]+"/entry-"+O[k-N.length]+".html");
</script></body></html>
"""
open("index.html", "w", encoding="utf-8").write(html)
print("index.html を更新しました:", len(ids[0]) + len(ids[1]), "件")
