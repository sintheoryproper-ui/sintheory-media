"""Builds shop/index.html: the Sin Theory link-in-bio page.
Every design links straight to its Fourthwall product page (hidden products are buyable by direct link).
Run: python3 shop/build.py  (set SALE=0 to drop the Black Friday banner)."""
import os, sys, html
sys.path.insert(0, "/home/claude/biz")
from catalog import rows

SALE = os.environ.get("SALE", "1") == "1"
STORE = "https://sin-theory-shop.fourthwall.com"
SLUG = {  # catalog id -> Fourthwall slug (verified against the live store)
    "04": "bitchaustion-funny-definition-tee", "05": "fuckarounditis-funny-definition-tee",
    "06": "dumbfuckery-funny-definition-tee", "07": "nope-acronym-funny-tee",
    "09": "i-own-a-shovel-dark-humor-tee", "11": "pray-for-my-coworkers-funny-work-tee",
    "12": "drafting-your-eulogy-sassy-tee-2", "13": "im-a-delight-sarcastic-tee",
    "14": "resting-face-warning-label-tee", "20": "not-licensed-to-work-with-animals-tee",
    "24": "assholiday-funny-definition-tee", "26": "whole-basement-dark-side-tee",
    "27": "im-not-bossy-funny-tee", "28": "keep-talking-writing-my-alibi-tee",
    "29": "meant-every-word-sarcastic-tee", "30": "i-know-where-the-trunk-is-tee",
    "31": "cant-fix-stupid-funny-tee", "32": "yall-need-jesus-funny-tee",
}
LUXE = {"12": "drafting-your-eulogy-sassy-tee-luxe"}
# Order: strongest sellers first (appeal), then the rest
items = sorted([r for r in rows() if r["launch"]], key=lambda r: (-r["appeal"], r["id"]))

def price(p):
    return f'<s>${p}</s> <b>${p*0.8:.2f}</b>' if SALE else f'<b>${p}</b>'

cards = []
for r in items:
    slug = SLUG[r["id"]]; luxe = LUXE.get(r["id"], slug + "-luxe")
    phrase = html.escape(r["phrase"])
    cards.append(f'''<article class="card">
  <a class="img" href="{STORE}/products/{slug}"><img src="img/{r['file']}.jpg" alt="{html.escape(r['title'])}" loading="lazy" width="640" height="640"></a>
  <h2>{phrase}</h2>
  <div class="buy">
    <a class="btn" href="{STORE}/products/{slug}">Classic <span>{price(26)}</span></a>
    <a class="btn alt" href="{STORE}/products/{luxe}">Luxe <span>{price(30)}</span></a>
  </div>
</article>''')

banner = '''<div class="sale"><strong>Black Friday: 20% off everything</strong><span>Applied automatically at checkout. No code. Ends Cyber Monday, Nov 30.</span></div>''' if SALE else ""

page = f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sin Theory Shop</title>
<meta name="description" content="Sarcastic tees for people whose patience has a dress code. Printed to order, shipped in the US in 5-10 business days.">
<meta property="og:title" content="Sin Theory Shop"><meta property="og:image" content="img/logo.png">
<style>
:root{{--bg:#0b0b0c;--card:#151517;--ink:#f3f0ea;--mute:#a9a6a0;--red:#c8102e;--line:#2a2a2e}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}}
header{{text-align:center;padding:28px 16px 8px}}header img{{width:min(260px,70vw);height:auto}}
header p{{color:var(--mute);margin:8px auto 0;max-width:34em;font-size:15px}}
.sale{{margin:18px auto 6px;max-width:880px;border:1px solid var(--red);background:linear-gradient(90deg,#2a070d,#160609);border-radius:12px;padding:14px 16px;text-align:center}}
.sale strong{{display:block;font-size:20px;letter-spacing:.02em}}.sale span{{color:#e9c9cf;font-size:14px}}
main{{max-width:880px;margin:0 auto;padding:12px 16px 40px;display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}}
.img img{{display:block;width:100%;height:auto;background:#1c1c1f}}
h2{{font-size:16px;font-weight:600;margin:12px 14px 10px;flex:1}}
.buy{{display:flex;gap:8px;padding:0 14px 14px}}
.btn{{flex:1;text-align:center;text-decoration:none;color:#fff;background:var(--red);border-radius:10px;padding:10px 6px;font-weight:600;font-size:14px}}
.btn.alt{{background:transparent;border:1px solid #55555c}}.btn span{{display:block;font-weight:400;font-size:13px;opacity:.92}}
.btn s{{opacity:.6}}.btn:focus-visible,.img:focus-visible{{outline:2px solid #fff;outline-offset:2px}}
footer{{text-align:center;color:var(--mute);font-size:13px;padding:0 16px 32px}}footer a{{color:var(--ink)}}
</style></head><body>
<header><img src="img/logo.png" alt="Sin Theory" width="647" height="300">
<p>Sarcastic tees for people whose patience has a dress code. Printed to order, ships in the US in 5–10 business days.</p></header>
{banner}
<main>
{chr(10).join(cards)}
</main>
<footer>Larger sizes cost a little more. <a href="{STORE}">Full store</a> · Misprints replaced free within 30 days.</footer>
</body></html>'''
open(os.path.join(os.path.dirname(__file__), "index.html"), "w").write(page)
print(len(items), "designs")
