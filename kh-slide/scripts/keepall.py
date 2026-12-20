#!/usr/bin/env python3
"""한글 낱말 안에서 줄이 바뀌지 않게 한다 (kh-slide).

Slides는 한글을 글자 사이 아무 데서나 줄바꿈하고(예: "물\\n어"), CSS word-break: keep-all은 Slides가 버린다.
그래서 화면에 보이는 글자 안, 한글이 든 낱말의 글자 사이에 보이지 않는 U+2060(WORD JOINER)을 넣어
띄어쓰기에서만 줄이 바뀌게 한다. 태그·속성값·발표 노트(<aside>)·<svg>는 건드리지 않는다. 여러 번 돌려도 같다.

  python3 keepall.py <slide.html> [...]      # 제자리 수정
  python3 keepall.py --strip <slide.html>   # 넣은 문자를 모두 뺌
"""
import re, sys

WJ = "⁠"
HANGUL = re.compile(r"[가-힣ㄱ-ㆎ]")

def join_token(tok):
    if not HANGUL.search(tok): return tok
    tok = tok.replace(WJ, "")
    # 엔티티(&amp; 등)는 쪼개지 않음
    parts = re.split(r"(&[#\w]+;)", tok)
    out = []
    for p in parts:
        if p.startswith("&") and p.endswith(";"): out.append(p)
        else: out.append(WJ.join(p))
    return WJ.join(x for x in out if x)

def process_text(t):
    return re.sub(r"[^\s<>]+", lambda m: join_token(m.group(0)), t)

def process(html):
    out, i = [], 0
    skip = re.compile(r"<(aside|svg)\b.*?</\1>", re.S)
    for m in skip.finditer(html):
        out.append(_proc(html[i:m.start()])); out.append(m.group(0)); i = m.end()
    out.append(_proc(html[i:]))
    return "".join(out)

def _proc(seg):
    # 태그 밖의 글자만
    return re.sub(r">([^<]+)<", lambda m: ">" + process_text(m.group(1)) + "<", seg)

def main():
    args = sys.argv[1:]; strip = "--strip" in args; files = [a for a in args if a != "--strip"]
    for f in files:
        s = open(f, encoding="utf-8").read()
        t = s.replace(WJ, "") if strip else process(s)
        if t != s: open(f, "w", encoding="utf-8").write(t)
        print(f, "ok")

if __name__ == "__main__":
    main()
