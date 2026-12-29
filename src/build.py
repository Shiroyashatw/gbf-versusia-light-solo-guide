# -*- coding: utf-8 -*-
import os, re, html, importlib.util
W = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("glossary", os.path.join(W, "glossary.py"))
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
names = sorted(g.NAMES.items(), key=lambda kv: -len(kv[0]))
vocab = sorted(g.VOCAB.items(), key=lambda kv: -len(kv[0]))
name_re = re.compile("|".join(re.escape(k) for k, _ in names))
vocab_re = re.compile("|".join(re.escape(k) for k, _ in vocab))
NAMES = dict(g.NAMES); VOCAB = dict(g.VOCAB)
TAG = r"(<!--.*?-->|</?[a-zA-Z][^<>]*>)"
def tr_text(seg):
    seg = name_re.sub(lambda m: "<span class='tm' data-jp='%s'>%s</span>" % (m.group(0), NAMES[m.group(0)][0]) if NAMES[m.group(0)][0] != m.group(0) else "<span class='tm'>%s</span>" % m.group(0), seg)
    parts = re.split(TAG, seg)
    return "".join(p if p.startswith("<") else vocab_re.sub(lambda m: VOCAB[m.group(0)], p) for p in parts)
def tr_html(s):
    parts = re.split(TAG, s); out = []; raw = 0
    for p in parts:
        if p.startswith("<"):
            if re.match(r"<span\s+class=['\"]raw['\"]", p): raw += 1
            elif raw and p.startswith("</span"): raw -= 1
            out.append(p)
        else:
            out.append(p if raw else tr_text(p))
    return "".join(out)
import static_render as SR
DATA = SR.load_data()
t = open(os.path.join(W, "template.html"), encoding="utf-8").read()
head, body = t.split('<div class="wrap">', 1)
body, script = body.split("<script>", 1)
body = tr_html(body)
rows = ["<tr><td>%s</td><td class='jp'>%s</td><td>%s</td></tr>" % (html.escape(zh), html.escape(jp), html.escape(src)) for jp, (zh, src) in g.NAMES.items()]
gl = "<div class='tscroll'><table><thead><tr><th>本頁用語</th><th>日文原名</th><th>來源／備註</th></tr></thead><tbody>%s</tbody></table></div>" % "".join(rows)
body = body.replace("<!--__GLOSSARY__-->", gl)
body = body.replace('<div id="ledger" class="tl red" aria-live="polite"></div>', '<div id="ledger" class="tl red" aria-live="polite">' + SR.render_ledger(DATA["RED"], "red", tr_html) + '<h3 class="route-h" style="margin-top:40px">青路線（78 T）</h3>' + SR.render_ledger(DATA["BLUE"], "blue", tr_html) + "</div>")
body = body.replace('<div id="codexbox"></div>', '<div id="codexbox">' + SR.render_codex(DATA["OMENS"], tr_html) + "</div>")
assert "pband" in body and "ocard" in body
d = "\n".join(open(os.path.join(W, f), encoding="utf-8").read() for f in ("turns_red.js", "turns_blue.js", "omens.js", "now.js"))
d = tr_html(d)
out = head + '<div class="wrap">' + body + "<script>" + script.replace("/*__DATA__*/", d)
p = None  # artifact 版本在 repo 中不輸出
chk = re.sub(r"data-jp='[^']*'", "", out.split('<section id="glossary">')[0])
chk = re.sub(r'<span class="raw">.*?</span>', "", chk, flags=re.S)
print(len(out)); print("kana left:", sorted(set(re.findall(r"[゠-ヿ぀-ゟ]{2,}", chk)))[:40])

# ---- STANDALONE (GitHub Pages) ----
site = os.path.dirname(W)
os.makedirs(site, exist_ok=True)
sa_head, sa_body = out.split('<div class="wrap">', 1)
sa_head = sa_head.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
standalone = ('<!DOCTYPE html>\n<html lang="zh-Hant">\n<head>\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
    '<meta name="description" content="碧藍幻想 維薩西婭（極媽）光屬單人攻略：ibuki 影片逐回合操作、特動圖鑑、突發狀況速查、NGA 對照">\n'
    + sa_head.strip() + '\n<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}img{max-width:100%}</style>\n</head>\n<body>\n<div class="wrap">' + sa_body.rstrip() + '\n</body>\n</html>\n')
open(os.path.join(site, "index.html"), "w", encoding="utf-8").write(standalone)
open(os.path.join(site, ".nojekyll"), "w").close()
print("standalone:", os.path.join(site, "index.html"), len(standalone))
