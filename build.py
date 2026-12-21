# ব্যবহার: posts.json এডিট করে `python build.py` চালান। সাইটের সব পেজ নতুন করে তৈরি হবে।
import json, html, pathlib
SITE_URL = "https://mdmohibullahmia99-afk.github.io/dindolil"   # সাইটের ঠিকানা (শেষে / দেবেন না)
SITE_NAME = "দ্বীন ও দলিল"
SITE_DESC = "বাংলা ভাষায় ইসলামিক আর্টিকেল, প্রশ্নোত্তর, কুরআন, হাদিস, সীরাত ও ইতিহাস বিষয়ক লেখা।"
CATS = ["ইসলাম", "কুরআন", "হাদিস", "সীরাত ও ইতিহাস", "তুলনামূলক ধর্মতত্ত্ব", "প্রশ্নোত্তর"]
root = pathlib.Path(__file__).parent
posts = json.loads((root / "posts.json").read_text(encoding="utf-8"))
posts.sort(key=lambda p: p["iso"], reverse=True)
e = html.escape

def page(title, desc, url, rel, inner, extra_head="", nav=""):
    return ('<!DOCTYPE html><html lang="bn"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{e(title)}</title><meta name="description" content="{e(desc)}">'
        f'<link rel="canonical" href="{SITE_URL}/{url}">'
        f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
        f'<meta property="og:type" content="website"><meta property="og:locale" content="bn_BD">'
        '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+Bengali:wght@500;700&family=Hind+Siliguri:wght@400;500;600&display=swap" rel="stylesheet">'
        f'<link rel="stylesheet" href="{rel}style.css">{extra_head}</head><body>'
        f'<header><div class="wrap"><div class="top"><a class="logo" href="{rel}index.html">{e(SITE_NAME)}</a>'
        '<div class="search"><input id="q" type="search" placeholder="লেখা খুঁজুন" aria-label="লেখা খুঁজুন"></div></div>'
        f'{nav}</div></header><div class="wrap"><main>{inner}</main></div>'
        f'<footer><div class="wrap">© {e(SITE_NAME)}</div></footer>')

out = root
nav = '<nav aria-label="ক্যাটাগরি"><button data-c="" aria-current="true">সব</button>' + "".join(f'<button data-c="{e(c)}">{e(c)}</button>' for c in CATS) + "</nav>"
js = """<script>
var c="",q="",P=document.querySelectorAll('.post'),E=document.getElementById('empty');
function f(){var n=0;P.forEach(function(p){var ok=(!c||p.dataset.cat===c)&&(!q||p.textContent.indexOf(q)>-1);p.hidden=!ok;if(ok)n++});E.hidden=n>0}
document.querySelectorAll('nav button').forEach(function(b){b.onclick=function(){c=b.dataset.c;document.querySelectorAll('nav button').forEach(function(x){x.removeAttribute('aria-current')});b.setAttribute('aria-current','true');f()}});
document.getElementById('q').oninput=function(){q=this.value.trim();f()};
</script>"""
items = "".join(
    f'<a class="post" href="{e(p["id"])}.html" data-cat="{e(p["cat"])}"><div class="meta"><span class="tag">{e(p["cat"])}</span>{e(p["date"])}</div>'
    f'<h2>{e(p["title"])}</h2><p>{e(p["body"][0])}</p></a>' for p in posts)
items += '<div class="empty" id="empty" hidden>কোনো লেখা পাওয়া যায়নি। অন্য ক্যাটাগরি বা অন্য শব্দ দিয়ে খুঁজুন।</div>'
(out / "index.html").write_text(page(f"{SITE_NAME} – বাংলা ইসলামিক আর্টিকেল", SITE_DESC, "", "", items + js, nav=nav), encoding="utf-8")

for p in posts:
    body = "".join(f"<p>{e(t)}</p>" for t in p["body"])
    inner = (f'<article><a class="back" href="index.html">← সব লেখা</a><div class="meta"><span class="tag">{e(p["cat"])}</span>{e(p["date"])}</div>'
             f'<h1>{e(p["title"])}</h1>{body}</article>')
    ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": p["title"],
                     "datePublished": p["iso"], "inLanguage": "bn", "articleSection": p["cat"],
                     "mainEntityOfPage": f'{SITE_URL}/{p["id"]}.html'}, ensure_ascii=False).replace("<", "\\u003c")
    desc = p["body"][0][:150]
    (out / f'{p["id"]}.html').write_text(
        page(f'{p["title"]} – {SITE_NAME}', desc, f'{p["id"]}.html', "", inner,
             extra_head=f'<script type="application/ld+json">{ld}</script>'), encoding="utf-8")

# posts.json-এ নেই এমন পুরোনো লেখার পেজ মুছে ফেলা (অন্য ফাইল, যেমন গুগলের যাচাই ফাইল, ছোঁয়া হয় না)
keep = {p["id"] + ".html" for p in posts} | {"index.html"}
for f in out.glob("*.html"):
    if f.name not in keep and 'rel="canonical"' in f.read_text(encoding="utf-8", errors="ignore"):
        f.unlink()

urls = [""] + [f'{p["id"]}.html' for p in posts]
(out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + "".join(f"<url><loc>{SITE_URL}/{u}</loc></url>" for u in urls) + "</urlset>", encoding="utf-8")
(out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
print("তৈরি হয়েছে:", len(posts), "টি লেখা")
