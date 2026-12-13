import asyncio, json, html, os
from playwright.async_api import async_playwright
from PIL import Image

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#ccc;font-family:"Noto Sans CJK KR",sans-serif;color:#2b0a12}
.s{width:540px;height:675px;position:relative;overflow:hidden;background:#f8f1ee;margin-bottom:10px}
.serif{font-family:"Noto Serif CJK KR",serif}
.bar{position:absolute;left:0;right:0;top:0;height:6px;background:linear-gradient(90deg,#8e0c2c,#b01e3c,#5a061b)}
.lab{position:absolute;left:34px;top:30px;font-size:12px;font-weight:700;letter-spacing:.12em;color:#8e0c2c}
.h{position:absolute;left:34px;right:34px;top:54px;font-family:"Noto Serif CJK KR";font-weight:700;font-size:28px;line-height:1.3;letter-spacing:-.02em}
.h em{font-style:normal;color:#8e0c2c}
.rule{position:absolute;left:34px;width:44px;height:3px;background:#c99a3e}
.ft{position:absolute;left:34px;right:34px;bottom:22px;display:flex;justify-content:space-between;font-size:11px;color:#7a6d63;letter-spacing:.06em}
.ft b{font-family:"Noto Serif CJK KR";color:#2b0a12;font-size:13px;margin-right:6px;letter-spacing:0}
.swipe{position:absolute;right:34px;bottom:46px;font-size:12px;color:#8e0c2c;font-weight:700}
.ph{position:absolute;overflow:hidden;border-radius:12px;box-shadow:0 8px 20px rgba(60,10,20,.2)}
.ph img{width:100%;height:100%;object-fit:cover;display:block}
.pc{position:absolute;left:10px;bottom:10px;background:rgba(43,10,18,.75);color:#fff;font-size:10px;padding:4px 10px;border-radius:10px}
.circ{position:absolute;width:150px;height:150px;border-radius:50%;overflow:hidden;border:5px solid #fff;box-shadow:0 0 0 3px #8e0c2c,0 10px 22px rgba(60,10,20,.25)}
.circ img{width:100%;height:100%;object-fit:cover}
.row{display:flex;gap:12px;align-items:flex-start;padding:12px 0;border-bottom:1px solid #ead7da}
.num{flex:0 0 26px;height:26px;border-radius:50%;background:#8e0c2c;color:#fff;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center}
.card{background:#fff;border-radius:14px;box-shadow:0 6px 16px rgba(90,6,27,.08)}
"""

def ft(i, n):
    return f'<div class="ft"><span><b>조앤아카데미</b>JOEN ACADEMY</span><span>{i} / {n}</span></div>'

def cover(d, i, n):
    return f'''<section class="s" style="background:#2b0a12">
<img src="{d['photo']}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{d.get('pos','center')}">
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(43,10,18,.15) 0%,rgba(90,6,27,.55) 45%,rgba(90,6,27,.95) 75%)"></div>
<div style="position:absolute;left:30px;top:300px;background:#c99a3e;color:#2b0a12;font-size:12px;font-weight:700;padding:5px 12px;border-radius:14px">{d['badge']}</div>
<div class="serif" style="position:absolute;left:30px;right:30px;top:338px;color:#fff;font-size:44px;font-weight:700;line-height:1.18;letter-spacing:-.02em">{d['title']}</div>
<div style="position:absolute;left:32px;right:30px;top:{d.get('subtop',500)}px;color:#ffe3e8;font-size:16px;line-height:1.55">{d['sub']}</div>
<div class="ft" style="color:#f2c9d1"><span><b style="color:#fff">조앤아카데미</b>JOEN ACADEMY</span><span>{i} / {n}</span></div></section>'''

def who(d, i, n):
    items=''.join(f'<div class="row"><div class="num">✓</div><div style="font-size:15px;line-height:1.5">{t}</div></div>' for t in d['items'])
    return f'''<section class="s"><div class="bar"></div><div class="lab">{d['lab']}</div><div class="h">{d['h']}</div><div class="rule" style="top:{d.get('rt',140)}px"></div>
<div style="position:absolute;left:34px;right:200px;top:{d.get('rt',140)+20}px">{items}</div>
<div class="circ" style="right:30px;top:{d.get('rt',140)+30}px"><img src="{d['photo']}" style="object-position:{d.get('pos','center')}"></div>
<div style="position:absolute;right:52px;top:{d.get('rt',140)+190}px;background:#8e0c2c;color:#fff;font-size:10px;padding:3px 10px;border-radius:10px">{d['cap']}</div>
<div class="swipe">옆으로 넘겨 보세요 →</div>{ft(i,n)}</section>'''

def steps(d, i, n):
    items=''.join(f'<div class="row"><div class="num">{k+1}</div><div><div style="font-size:16px;font-weight:700">{a}</div><div style="font-size:12.5px;color:#7a6d63;margin-top:3px;line-height:1.5">{b}</div></div></div>' for k,(a,b) in enumerate(d['items']))
    ph=f'<div class="ph" style="left:34px;right:34px;top:{d.get("pt",440)}px;height:{d.get("ph",170)}px"><img src="{d["photo"]}" style="object-position:{d.get("pos","center")}"><span class="pc">{d["cap"]}</span></div>' if d.get('photo') else ''
    return f'''<section class="s"><div class="bar"></div><div class="lab">{d['lab']}</div><div class="h">{d['h']}</div><div class="rule" style="top:{d.get('rt',140)}px"></div>
<div class="card" style="position:absolute;left:34px;right:34px;top:{d.get('rt',140)+18}px;padding:4px 18px">{items}</div>{ph}{ft(i,n)}</section>'''

def compare(d, i, n):
    rows=''.join(f'<div style="display:grid;grid-template-columns:1fr 1fr;border-bottom:1px solid #f1e3e5"><div style="padding:11px 14px;font-size:13px;color:#7a6d63">{a}</div><div style="padding:11px 14px;font-size:13px;font-weight:700;background:#fbe9ec">{b}</div></div>' for a,b in d['rows'])
    return f'''<section class="s"><div class="bar"></div><div class="lab">{d['lab']}</div><div class="h">{d['h']}</div><div class="rule" style="top:{d.get('rt',140)}px"></div>
<div class="card" style="position:absolute;left:34px;right:34px;top:{d.get('rt',140)+18}px;overflow:hidden"><div style="display:grid;grid-template-columns:1fr 1fr"><div style="padding:11px 14px;font-size:13px;font-weight:700;background:#e8dcd6;color:#7a6d63">{d['ha']}</div><div style="padding:11px 14px;font-size:13px;font-weight:700;background:#8e0c2c;color:#fff">{d['hb']}</div></div>{rows}</div>
<div class="ph" style="left:34px;right:34px;top:{d.get('pt',450)}px;height:{d.get('ph',160)}px"><img src="{d['photo']}" style="object-position:{d.get('pos','center')}"><span class="pc">{d['cap']}</span></div>{ft(i,n)}</section>'''

def fear(d, i, n):
    return f'''<section class="s" style="background:linear-gradient(170deg,#8e0c2c,#5a061b);color:#fff"><div class="lab" style="color:#ffc2cd">{d['lab']}</div>
<div class="h" style="color:#fff">{d['h']}</div>
<div style="position:absolute;left:34px;right:34px;top:{d.get('qt',150)}px;background:rgba(255,255,255,.12);border:1px solid rgba(255,194,205,.4);border-radius:14px;padding:16px 18px"><div style="font-size:13px;color:#ffc2cd;font-weight:700">이런 걱정</div><div class="serif" style="font-size:19px;font-weight:700;margin-top:6px;line-height:1.45">{d['q']}</div></div>
<div style="position:absolute;left:34px;right:34px;top:{d.get('at',272)}px;background:#fff;color:#2b0a12;border-radius:14px;padding:16px 18px"><div style="font-size:13px;color:#8e0c2c;font-weight:700">조앤아카데미에서는</div><div style="font-size:15px;margin-top:8px;line-height:1.65">{d['a']}</div></div>
<div class="circ" style="right:34px;bottom:62px;width:120px;height:120px"><img src="{d['photo']}" style="object-position:{d.get('pos','center')}"></div>
<div style="position:absolute;left:34px;bottom:72px;right:180px;font-size:12px;color:#f2c9d1;line-height:1.5">{d.get('note','')}</div>
<div class="ft" style="color:#f2c9d1"><span><b style="color:#fff">조앤아카데미</b>JOEN ACADEMY</span><span>{i} / {n}</span></div></section>'''

def check(d, i, n):
    items=''.join(f'<div class="row" style="padding:10px 0"><div style="flex:0 0 22px;height:22px;border:2px solid #8e0c2c;border-radius:5px;color:#8e0c2c;font-size:14px;font-weight:700;display:flex;align-items:center;justify-content:center">✓</div><div style="font-size:14.5px;line-height:1.5">{t}</div></div>' for t in d['items'])
    return f'''<section class="s"><div class="bar"></div><div class="lab">{d['lab']}</div><div class="h">{d['h']}</div><div class="rule" style="top:{d.get('rt',140)}px"></div>
<div class="card" style="position:absolute;left:34px;right:34px;top:{d.get('rt',140)+18}px;padding:6px 20px">{items}</div>
<div style="position:absolute;left:34px;right:34px;bottom:52px;text-align:center;font-size:13px;color:#8e0c2c;font-weight:700">{d.get('save','📌 학원 상담 전에 꺼내 보도록 저장해 두세요')}</div>{ft(i,n)}</section>'''

def cta(d, i, n):
    return f'''<section class="s" style="background:#2b0a12">
<img src="{d['photo']}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:{d.get('pos','center')};opacity:.45">
<div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(90,6,27,.6),rgba(43,10,18,.92))"></div>
<div class="lab" style="color:#ffc2cd">{d['lab']}</div>
<div class="serif" style="position:absolute;left:34px;right:34px;top:70px;color:#fff;font-size:30px;font-weight:700;line-height:1.32">{d['h']}</div>
<div style="position:absolute;left:34px;right:34px;top:{d.get('bt',250)}px;display:flex;flex-direction:column;gap:8px">{''.join(f'<div style="background:rgba(255,255,255,.12);border:1px solid rgba(255,194,205,.35);border-radius:10px;padding:10px 14px;color:#fff;font-size:14px">{t}</div>' for t in d['facts'])}</div>
<div style="position:absolute;left:34px;right:34px;bottom:60px;background:#fff;border-radius:16px;padding:18px 20px">
<div style="font-size:13px;color:#8e0c2c;font-weight:700">{d['ctal']}</div>
<div class="serif" style="font-size:30px;font-weight:700;color:#8e0c2c;margin-top:4px">02-517-1017</div>
<div style="font-size:12px;color:#55493f;margin-top:4px">서울 광진구 군자역 도보 3분 · joenacademy.kr</div></div>
<div class="ft" style="color:#f2c9d1"><span><b style="color:#fff">조앤아카데미</b>JOEN ACADEMY</span><span>{i} / {n}</span></div></section>'''

F = dict(cover=cover, who=who, steps=steps, compare=compare, fear=fear, check=check, cta=cta)

async def render(posts):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 600, "height": 800}, device_scale_factor=2)
        for name, slides in posts.items():
            n = len(slides)
            body = ''.join(F[s['t']](s, k + 1, n) for k, s in enumerate(slides))
            open(f'{name}.html', 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>')
            await pg.goto(f'file://{os.getcwd()}/{name}.html')
            await pg.wait_for_timeout(800)
            els = await pg.query_selector_all('section.s')
            for k, e in enumerate(els):
                fn = f'out/{name}_{k+1}.png'
                await e.screenshot(path=fn)
                Image.open(fn).convert('RGB').resize((1080, 1350), Image.LANCZOS).save(fn.replace('.png', '.jpg'), quality=88)
        await b.close()

if __name__ == '__main__':
    import sys
    posts = json.load(open(sys.argv[1]))
    import os; os.makedirs('out', exist_ok=True)
    asyncio.run(render(posts))
