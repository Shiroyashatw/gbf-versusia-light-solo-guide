# -*- coding: utf-8 -*-
# 建置時預先把逐 T 與特動圖鑑渲染成靜態 HTML（不依賴 JS），JS 載入後再接手做篩選。
import re, json, subprocess, os
W = os.path.dirname(os.path.abspath(__file__))
VID = "https://www.youtube.com/watch?v=17x_Ffb-Orc&t="

def load_data():
    js = "\n".join(open(os.path.join(W, f), encoding="utf-8").read() for f in ("turns_red.js", "turns_blue.js", "omens.js"))
    code = "const window={};" + js + ";process.stdout.write(JSON.stringify({RED:window.RED,BLUE:window.BLUE,OMENS:window.OMENS}))"
    out = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return json.loads(out)

def plain(s): return re.sub(r"<[^>]+>", "", s)
def esc(s): return re.sub(r"&(?!amp;|lt;|gt;)", "&amp;", s)
def fmt(sec): return "%d:%02d" % (sec // 60, sec % 60)
def omen_kind(o):
    if not o or o.startswith("—"): return None
    if re.search(r"神撃|神擊", o): return "shin"
    if re.search(r"浄土|淨土|G100", o): return "boss"
    return "omen"
ACTORS = [
 ("s-main", r"^(主|尤姆斯堡|寶藏尋獵|北境之王|ヨム|トレハン|ノルデン)"),
 ("s-uni", r"^(尤妮|ユニ|活力煥然|把握今朝|平衡之啟|シーズ|リヴァイタライズ|ポルタ)"),
 ("s-rosa", r"^(蘿莎米婭|ロザミア|碎鎧符|轉開符|共鳴符|陸踏符)"),
 ("s-vaj", r"^(瓦姬拉|ヴァジラ|戌躍|腕白|犬神)"),
 ("s-kou", r"^(蔻|コウ|狐之|玖之)"),
 ("s-zoe", r"^(聖誕佐伊|佐伊|ゾーイ|聖潔期願|稜鏡)"),
 ("s-mak", r"^(瑪蔻拉|マコラ|二兔|卯為|脫兔|花折)"),
 ("s-mkr", r"^(聖誕瑪琪拉|瑪琪拉|マキラ|浮聖|飛鳥)"),
 ("s-sum", r"^(召喚|快速召喚|好友召喚|宙斯|零零零|000|至高秩序|神盾|戈德)"),
 ("s-fc", r"^(FC|DC|全連鎖|致命連鎖|次元連鎖)"),
 ("s-heal", r"^(回復|治癒藥水|萬能藥水)"),
 ("s-stamp", r"^(貼圖|Stamp)"),
 ("s-atk", r"^(攻撃|攻擊|防禦 後攻撃|防禦 後攻擊)"),
]
def actor(seg):
    p = plain(seg).strip()
    for cls, rx in ACTORS:
        if re.search(rx, p): return cls
    return ""
def split_steps(s):
    out = []; cur = ""; depth = 0; tag = False
    for ch in s:
        if ch == "<": tag = True
        elif ch == ">": tag = False
        if not tag:
            if ch in "（(": depth += 1
            elif ch in "）)": depth = max(0, depth - 1)
        if ch == "→" and depth == 0 and not tag:
            if cur.strip(): out.append(cur)
            cur = ""; continue
        cur += ch
    if cur.strip(): out.append(cur)
    return out
def guards(gd):
    p = plain(gd)
    if not p or "全 OFF" in p: return set()
    left = p.split("ON")[0]
    return set(int(x) for x in re.findall(r"[1-4]", left))

def render_ledger(D, route, tr):
    h = []
    for ph in D["phases"]:
        rows = [t for t in D["turns"] if ph[1] <= t[0] <= ph[2]]
        if not rows: continue
        hp0, hp1 = rows[0][2], rows[-1][2]
        note = ph[3] if len(ph) > 3 and ph[3] else ""
        main, _, warn = tr(note).partition("突發：")
        h.append('<div class="pband"><div class="pt"><h3>%s</h3><span class="pm num">T%d%s ・ 敵 HP %s%%%s ・ %s</span></div>%s%s</div>' % (
            tr(ph[0]), ph[1], ("–T%d" % ph[2]) if ph[2] > ph[1] else "", hp0, (" → %s%%" % hp1) if hp1 != hp0 else "", fmt(rows[0][1]),
            ('<p class="pn">%s</p>' % esc(main.strip())) if main.strip() else "", ('<p class="pw">%s</p>' % esc(warn.strip())) if warn.strip() else ""))
        for t in rows:
            T, sec, hp, om, ac, gd, nt = t[:7]
            om, ac, gd, nt = tr(om), tr(ac), tr(gd), tr(nt)
            k = omen_kind(om)
            steps = "".join('<li class="%s">%s</li>' % (actor(s), esc(s.strip())) for s in split_steps(ac))
            g = guards(gd)
            ghtml = '<span class="guard" title="防禦 ON 的位置">防禦 ' + "".join('<i class="%s">%s</i>' % ("on" if i in g else "", "主" if i == 1 else str(i)) for i in (1, 2, 3, 4)) + "</span>"
            badge = ('<span class="badge %s">%s %s</span>' % ({"shin": "red", "boss": "violet", "omen": "gold"}[k], {"shin": "☠", "boss": "✦", "omen": "⚠"}[k], esc(om))) if k else '<span class="badge gray">無預兆</span>'
            h.append('<article class="turn%s" id="%s%d"><div class="rail"><a class="tn" href="%s%ds" target="_blank" rel="noopener" title="YouTube %s">T%d</a><span class="ts num">%s</span></div>'
                     '<div class="tcard"><div class="top"><span class="hp num"><span class="hpbar"><i style="--p:%s%%"></i></span>%s%%</span>%s%s</div><ol class="steps">%s</ol>%s</div></article>' % (
                (" " + k) if k else "", route[0], T, VID, sec, fmt(sec), T, fmt(sec), hp, hp, badge, ghtml, steps,
                ('<p class="tnote">%s</p>' % esc(nt)) if nt else ""))
    return "".join(h)

def render_codex(OM, tr):
    groups = []; m = {}
    for o in OM:
        if o["g"] not in m: m[o["g"]] = []; groups.append(o["g"])
        m[o["g"]].append(o)
    out = []
    for g in groups:
        cards = "".join(
            '<div class="ocard r%s" data-r="%s"><div class="oh"><div class="on">%s</div><span class="pill %s">%s</span></div>'
            '<div class="row"><i>◆</i><div><b>條件</b>　%s</div></div><div class="row"><i>✦</i><div><b>效果</b>　%s</div></div>'
            '<div class="row how"><i>➤</i><div><b>這套</b>　%s</div></div><div><span class="v v-%s">%s</span></div></div>' % (
                o["r"], o["r"], esc(tr(o["n"])), {"赤": "red", "青": "blue"}.get(o["r"], "gray"), o["r"], esc(tr(o["c"])), esc(tr(o["e"])), esc(tr(o["h"])), o["v"], o["v"])
            for o in m[g])
        out.append('<div class="ogroup" data-g="%s"><h3>%s</h3><div class="ogrid">%s</div></div>' % (g, tr(g), cards))
    return "".join(out)
