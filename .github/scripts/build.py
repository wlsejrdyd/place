"""장소 폴더(info.txt + 사진)를 읽어 _site/ 에 페이지를 만든다.
폴더 규칙: <영문폴더>/info.txt, 사진은 그 폴더나 img/ 안. 파일명이 map* = 지도, menu* = 메뉴판, 나머지 = 사진.
"""
import html, pathlib, shutil, sys, urllib.parse
from PIL import Image, ImageOps

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
OUT = ROOT / "_site"
EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic"}
MAXW = 1280  # 폰 원본(수 MB)을 줄여서 페이지가 빨리 열리게

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    EXT.discard(".heic")

CSS = """:root{--bg:#0d1117;--card:#161b22;--line:#30363d;--fg:#e6edf3;--mut:#8b949e;--acc:#3fb950;--key:#79c0ff;--str:#a5d6ff}
*{box-sizing:border-box;margin:0}
body{background:var(--bg);color:var(--fg);font:16px/1.6 -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic",sans-serif}
main{max-width:640px;margin:0 auto;padding:16px}
.mono{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-size:13px}
.term{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.bar{display:flex;gap:6px;padding:10px 12px;border-bottom:1px solid var(--line)}
.bar i{width:11px;height:11px;border-radius:50%;background:#ff5f56}.bar i+i{background:#ffbd2e}.bar i+i+i{background:#27c93f}
.term pre{padding:12px 14px;white-space:pre-wrap;word-break:break-all}
.p{color:var(--acc)}.k{color:var(--key)}.s{color:var(--str)}.c{color:var(--mut)}
.cur::after{content:"\\258B";animation:b 1s steps(1) infinite}@keyframes b{50%{opacity:0}}
a{color:var(--key);text-decoration:none}
h2{margin:28px 0 10px;font-size:14px;color:var(--mut)}
h2::before{content:"## ";color:var(--acc)}
img{display:block;width:100%;height:auto;border-radius:10px;border:1px solid var(--line);cursor:zoom-in}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.grid img{aspect-ratio:1;object-fit:cover}
.stack img+img{margin-top:8px}
.btns{display:flex;gap:8px;margin-top:10px}
.btns a{flex:1;text-align:center;padding:12px;border-radius:10px;border:1px solid var(--line);background:var(--card);color:var(--fg);font-weight:600}
.btns a:hover{border-color:var(--acc)}
footer{margin:36px 0 12px;text-align:center;color:var(--mut)}
dialog{border:0;padding:0;background:transparent;max-width:100vw;max-height:100vh}
dialog::backdrop{background:rgba(0,0,0,.9)}
dialog img{max-width:96vw;max-height:92vh;width:auto;border:0;cursor:zoom-out}"""

ZOOM = """<dialog id="z"></dialog>
<script>
const z=document.getElementById('z'),zi=z.appendChild(new Image());
document.querySelectorAll('main img').forEach(i=>i.onclick=()=>{zi.src=i.src;zi.alt=i.alt;z.showModal()});
z.onclick=()=>z.close();
</script>"""

BAR = '<div class="bar"><i></i><i></i><i></i></div>'
e = html.escape


def page(title, body, extra=""):
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
{extra}<style>{CSS}</style>
</head>
<body>
<main>
{body}
</main>
</body>
</html>
"""


def read_info(p):
    info = {}
    for line in p.read_text(encoding="utf-8-sig").splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            info[k.strip().lower()] = v.strip()
    return info


def copy_images(src_dir, dst_dir):
    """사진을 줄여 dst_dir 에 저장하고 저장된 파일명 목록을 돌려준다."""
    files = sorted(f for d in (src_dir, src_dir / "img") if d.is_dir()
                   for f in d.iterdir() if f.suffix.lower() in EXT)
    dst_dir.mkdir(parents=True, exist_ok=True)
    out = []
    for f in files:
        name = f.stem + ".jpg"
        with Image.open(f) as im:
            im = ImageOps.exif_transpose(im)  # 폰 사진 세로/가로 회전 정보 반영
            im.thumbnail((MAXW, MAXW * 2))
            im.convert("RGB").save(dst_dir / name, quality=82, optimize=True, progressive=True)
        out.append(name)
    return out


def build_place(slug, d):
    info = read_info(d / "info.txt")
    name = info.get("name", slug)
    imgs = copy_images(d, OUT / slug / "img")
    maps = [i for i in imgs if i.lower().startswith("map")]
    menus = [i for i in imgs if i.lower().startswith("menu")]
    photos = [i for i in imgs if i not in maps and i not in menus]

    fields = [(k, info[k]) for k in ("addr", "near", "type", "memo") if info.get(k)]
    json = ",\n".join([f'  <span class="k">"name"</span>: <span class="s">"{e(name)}"</span>'] +
                      [f'  <span class="k">"{k}"</span>: <span class="s">"{e(v)}"</span>' for k, v in fields])
    body = [f'<div class="term">{BAR}<pre class="mono"><span class="p">~$</span> cat place.json\n{{\n{json}\n}}\n'
            f'<span class="p">~$</span> <span class="cur"></span></pre></div>']

    q = urllib.parse.quote(info.get("addr") or name)
    if maps or info.get("addr"):
        body.append("<h2>위치</h2>")
        body += [f'<img src="img/{m}" alt="{e(name)} 지도">' for m in maps]
        body.append(f'<div class="btns"><a href="https://map.naver.com/p/search/{q}">네이버지도</a>'
                    f'<a href="https://map.kakao.com/?q={q}">카카오맵</a></div>')
    if photos:
        cls = "grid" if len(photos) > 1 else "stack"
        body.append(f'<h2>사진</h2><div class="{cls}">' +
                    "".join(f'<img src="img/{p}" alt="{e(name)} 사진" loading="lazy">' for p in photos) + "</div>")
    if menus:
        body.append('<h2>메뉴판</h2><div class="stack">' +
                    "".join(f'<img src="img/{m}" alt="{e(name)} 메뉴판" loading="lazy">' for m in menus) + "</div>")
    body.append('<footer class="mono"><a href="../">cd ..</a><br>// built with Claude Code · hosted on GitHub Pages</footer>')

    og = f'<meta property="og:title" content="{e(name)}">\n'
    if photos:
        og += f'<meta property="og:image" content="img/{photos[0]}">\n'
    (OUT / slug / "index.html").write_text(page(name, "\n".join(body) + "\n" + ZOOM, og), encoding="utf-8")
    return name, info


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    rows = []
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and (p / "info.txt").exists()):
        name, info = build_place(d.name, d)
        note = " · ".join(x for x in (name, info.get("near"), info.get("type")) if x)
        rows.append(f'<a href="{e(d.name)}/">{e(d.name)}/</a>  <span class="c"># {e(note)}</span>')
        print("built", d.name)
    ls = "\n".join(rows) or '<span class="c">(비어 있음)</span>'
    body = (f'<div class="term">{BAR}<pre class="mono"><span class="p">~/place$</span> ls\n{ls}\n'
            f'<span class="p">~/place$</span> <span class="cur"></span></pre></div>')
    (OUT / "index.html").write_text(page("place", body), encoding="utf-8")


if __name__ == "__main__":
    main()
