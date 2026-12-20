#!/usr/bin/env python3
"""원문 파일의 핵심 줄을 창 모양 캡처 PNG로 만든다 (kh-slide).

예)
  python3 capture.py --src robots.txt --url www.11st.co.kr/robots.txt --date 2026-12-20 \
      --lines 1-2,11-17,28-30 --hl "OAI-SearchBot|Google-Extended" --hl "^Allow: /products" --out rb_11st.png
  python3 capture.py --src robots.txt --url www.example.com/robots.txt --date 2026-12-20 \
      --lines 27-33,53-57 --hl "Content-Signal" --key 53,54 --out robots.png
  python3 capture.py --jsonld page.html --url "www.kurly.com/goods/1001345818 · JSON-LD" --date 2026-12-20 \
      --pick Product --lines 1-4,10,27-31 --hl '"offers"|"price"' --out jl_kurly.png

- --lines: 보일 줄 범위(원문 행 번호). 범위 사이는 "…"로 생략 표시. 비우면 앞 20줄.
- --hl: 회색 굵게 강조할 줄의 정규식(여러 번 가능).
- --key: 노란색으로 강조할 원문 행 번호(쉼표). 슬라이드의 초점 한 곳에만 쓴다.
- --jsonld: HTML 파일에서 첫 application/ld+json을 꺼내 들여쓰기해 보여 준다. --pick 타입이 있으면 @graph 안에서 그 타입만.
- 긴 줄은 --cut 글자에서 자른다(기본 170, 문장 끝 우선).
헤드리스 Chrome으로 그리며, 사용자의 브라우저 창은 건드리지 않는다(임시 user-data-dir).
"""
import argparse, html, json, os, re, subprocess, sys, tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

def parse_ranges(spec, n):
    if not spec: return [(1, min(n, 20))]
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out.append((int(a), int(b or a)))
    return out

def cut(t, n):
    if len(t) <= n: return t
    i = t.find(".", int(n * 0.85))
    return (t[:i + 1] if 0 < i < n * 1.5 else t[:n]) + " …"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src"); ap.add_argument("--jsonld"); ap.add_argument("--pick")
    ap.add_argument("--url", required=True); ap.add_argument("--date", required=True)
    ap.add_argument("--lines", default=""); ap.add_argument("--hl", action="append", default=[])
    ap.add_argument("--key", default=""); ap.add_argument("--cut", type=int, default=170)
    ap.add_argument("--width", type=int, default=560); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.jsonld:
        s = open(a.jsonld, encoding="utf-8", errors="ignore").read()
        blocks = re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', s, re.S)
        if not blocks: sys.exit("JSON-LD 없음")
        j = json.loads(blocks[0])
        if a.pick:
            items = j.get("@graph", j if isinstance(j, list) else [j]) if isinstance(j, dict) else j
            j = next((g for g in items if g.get("@type") == a.pick), j)
        L = json.dumps(j, ensure_ascii=False, indent=2).splitlines()
    else:
        L = open(a.src, encoding="utf-8", errors="ignore").read().splitlines()
    key = {int(x) for x in a.key.split(",") if x.strip()}
    rows = []
    for k, (s0, s1) in enumerate(parse_ranges(a.lines, len(L))):
        if k: rows.append(("…", ""))
        rows += [(i, cut(L[i - 1], a.cut)) for i in range(s0, min(s1, len(L)) + 1)]
    out = []
    for n, t in rows:
        cls = " on" if n in key else (" on2" if t and any(re.search(h, t) for h in a.hl) else "")
        out.append(f'<div class="l{cls}"><span class="n">{n}</span><span class="t">{html.escape(t) or "&nbsp;"}</span></div>')
    doc = f'''<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;background:#111}} .w{{width:{a.width}px;background:#1b1b1b;border:1px solid #3a3a3a;font-family:Menlo,Consolas,monospace}}
.bar{{background:#2b2b2b;padding:10px 14px;display:flex;justify-content:space-between;font:600 17px -apple-system,'Apple SD Gothic Neo',sans-serif;color:#ddd}}
.bar .d{{color:#999;font-weight:400}} .b{{padding:10px 0 12px}}
.l{{display:flex;font-size:18px;line-height:1.5;color:#cfcfcf;padding:0 14px 0 0;white-space:pre-wrap;word-break:break-all}}
.n{{width:46px;flex:none;text-align:right;padding-right:12px;color:#666}}
.on{{background:#3a3300;color:#FFD400;font-weight:700}} .on .n{{color:#FFD400}}
.on2{{background:#333;color:#fff;font-weight:700}} .on2 .n{{color:#ccc}}
</style></head><body><div class="w"><div class="bar"><span>{html.escape(a.url)}</span><span class="d">{html.escape(a.date)}</span></div><div class="b">{"".join(out)}</div></div></body></html>'''
    tmp = tempfile.mkdtemp(prefix="khcap_")
    hp = os.path.join(tmp, "c.html"); open(hp, "w", encoding="utf-8").write(doc)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/ud", "--hide-scrollbars",
                    "--force-device-scale-factor=2", f"--window-size={a.width + 2},1600", f"--screenshot={a.out}", "file://" + hp],
                   capture_output=True, timeout=120)
    from PIL import Image
    im = Image.open(a.out).convert("RGB"); w, h = im.size; px = im.load(); y = h - 1
    while y > 0 and all(abs(px[x, y][0] - 17) < 4 for x in range(0, w, 20)): y -= 1
    im = im.crop((0, 0, w, y + 2)); im.save(a.out)
    print(a.out, im.size, f"3단 표시 높이≈{round(533 * im.size[1] / im.size[0])}px")

if __name__ == "__main__":
    main()
