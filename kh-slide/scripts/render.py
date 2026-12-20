#!/usr/bin/env python3
"""Slides 덱 폴더를 로컬에서 그려 점검한다 (kh-slide).

  python3 render.py <덱 루트(project/의 부모)> [--out DIR] [--slides id1,id2] [--blobmap map.json]

- 장별 PNG(sNN_<id>.png)와 4장 묶음 시트(sheetN.png)를 만든다. 클릭 단계(.fragment)는 모두 보인 상태로 그린다.
- --blobmap: {"<blob id>": "/abs/path.png"} — 업로드한 이미지(/_blob/<id>)를 로컬 파일로 바꿔 그린다.
- 장마다 노란색 사용 수(class y, .n.y, #FFD400)를 출력한다. 1을 넘으면 그 장의 초점이 하나인지 다시 본다.
- 로컬 Chrome 렌더는 Slides 화면과 줄바꿈이 조금 다를 수 있다(한글 줄바꿈 등). 넘침·겹침 확인용이다.
"""
import argparse, json, os, re, subprocess, sys, tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("--out"); ap.add_argument("--slides", default=""); ap.add_argument("--blobmap")
    a = ap.parse_args()
    P = os.path.join(a.root, "project")
    d = json.load(open(os.path.join(P, "deck.json"), encoding="utf-8"))
    order = [s for s in d["order"] if not a.slides or s in a.slides.split(",")]
    bm = json.load(open(a.blobmap)) if a.blobmap else {}
    css = open(os.path.join(P, "deck.css"), encoding="utf-8").read() + " .fragment{opacity:1 !important;transform:none !important}"
    links = "".join(f'<link rel="stylesheet" href="{f["href"]}">' for f in d.get("faces", {}).values() if f.get("href"))
    body = ""
    for s in order:
        h = open(os.path.join(P, "slides", f"{s}.html"), encoding="utf-8").read()
        n = len(re.findall(r'class="[^"]*\by\b[^"]*"', h)) + h.count("#FFD400")
        print(f"{s:14s} 노란색 {n}곳" + ("  ← 같은 행·카드 안이 아니면 초점이 여럿임, 확인" if n > 1 else ""))
        h = re.sub(r"<aside>.*?</aside>", "", h, flags=re.S)
        h = re.sub(r"/_blob/([0-9a-f]+)", lambda m: "file://" + bm.get(m.group(1), ""), h)
        body += h
    out = a.out or tempfile.mkdtemp(prefix="khrender_")
    os.makedirs(out, exist_ok=True)
    hp = os.path.join(out, "deck.html")
    open(hp, "w", encoding="utf-8").write(f'''<!doctype html><html><head><meta charset="utf-8">{links}<style>
html,body{{margin:0}} section{{width:1920px;height:1080px;position:relative;overflow:hidden;outline:2px solid red}}
h1,h2,h3,p{{margin:0}} table{{border-collapse:collapse}} th,td{{padding:.35em .6em;border-bottom:1px solid #444;text-align:left;vertical-align:top}}
{css}</style></head><body>{body}</body></html>''')
    png = os.path.join(out, "all.png")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={out}/ud", "--hide-scrollbars", "--allow-file-access-from-files",
                    f"--window-size=1920,{1080 * len(order)}", f"--screenshot={png}", "file://" + hp], capture_output=True, timeout=300)
    from PIL import Image
    im = Image.open(png)
    shots = []
    for i, s in enumerate(order):
        p = os.path.join(out, f"s{i + 1:02d}_{s}.png"); im.crop((0, i * 1080, 1920, (i + 1) * 1080)).save(p); shots.append(p)
    for k in range(0, len(shots), 4):
        c = Image.new("RGB", (1920, 1080), "white")
        for j, p in enumerate(shots[k:k + 4]):
            c.paste(Image.open(p).resize((960, 540)), ((j % 2) * 960, (j // 2) * 540))
        c.save(os.path.join(out, f"sheet{k // 4 + 1}.png"))
    print("출력:", out)

if __name__ == "__main__":
    main()
