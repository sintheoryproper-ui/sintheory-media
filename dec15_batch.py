"""Dec 15 expedited-shipping push: TikTok (clean only) + IG."""
import os, holiday_videos as H
from PIL import Image, ImageDraw
H.OUT = "/home/claude/sintheory-media/videos_dec15"; os.makedirs(H.OUT, exist_ok=True)

def chrome_with(banner):
    def chrome(im, ch):
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, H.VW, 150], fill=H.RED)
        H.center(d, banner, H.fit(d, banner, 1000, 90), 32, (255, 255, 255))
        d.rectangle([0, H.VH - 190, H.VW, H.VH - 40], fill=H.RED)
        t = H.cta_text(ch); H.center(d, t, H.fit(d, t, 1000, 96), H.VH - 168, (255, 255, 255))
    return chrome

def f_duo(a, b, title, ch, path):
    im = Image.new("RGB", (H.VW, H.VH), (226, 222, 214)); d = ImageDraw.Draw(im)
    H.center(d, title, H.fit(d, title, 1000, 120), 190, H.DARK)
    im.paste(H.tee(a, 760), (160, 430)); im.paste(H.tee(b, 760), (160, 1000))
    H.chrome(im, ch); im.save(path)

def build(name, ch, kind, banner, **kw):
    H.chrome = chrome_with(banner)
    fr, du = [], []; p = f"{H.FR}/{name}_{ch}"
    if kind == "quote":
        H.f_hook(kw["hook"], kw.get("sub"), ch, p + "_h.png"); fr.append(p + "_h.png"); du.append(2.6)
        H.f_product(kw["id"], kw.get("label"), ch, p + "_p.png"); fr.append(p + "_p.png"); du.append(3.4)
    elif kind == "three":
        H.f_hook(kw["hook"], kw.get("sub"), ch, p + "_h.png"); fr.append(p + "_h.png"); du.append(2.2)
        for k, (i, lab) in enumerate(zip(kw["ids"], kw["labels"])):
            H.f_product(i, lab, ch, f"{p}_{k}.png"); fr.append(f"{p}_{k}.png"); du.append(2.3)
    elif kind == "duo":
        H.f_hook(kw["hook"], kw.get("sub"), ch, p + "_h.png"); fr.append(p + "_h.png"); du.append(2.0)
        f_duo(kw["ids"][0], kw["ids"][1], kw["title"], ch, p + "_d.png"); fr.append(p + "_d.png"); du.append(4.5)
    elif kind == "grid":
        H.f_hook(kw["hook"], None, ch, p + "_h.png"); fr.append(p + "_h.png"); du.append(1.8)
        H.f_grid(kw["ids"], "PICK ONE. NO LYING.", ch, p + "_g.png"); fr.append(p + "_g.png"); du.append(5.5)
    H.f_end(ch, p + "_e.png"); fr.append(p + "_e.png"); du.append(1.4)
    out = f"{H.OUT}/{name}_{ch}.mp4"; H.render(fr, du, out); return out

B = "EXPEDITED: ORDER BY DEC 15"
SUB = "EXPEDITED US SHIPPING"
JOBS = [  # name, channel, kind, banner, kw
 ("d11a", "tt", "quote", B, dict(hook="5 DAYS LEFT\nTO ORDER\nFOR CHRISTMAS", sub=SUB, id="27")),
 ("d11b", "tt", "three", B, dict(hook="STOCKING\nSTUFFERS FOR\nTHE SARCASTIC", sub="3 THAT ALWAYS LAND", ids=["13", "20", "31"], labels=["FOR THE 'DELIGHTFUL' ONE", "FOR THE ONE OUT OF PATIENCE", "FOR THE EYE-ROLLER"])),
 ("d12a", "tt", "quote", B, dict(hook="4 DAYS LEFT\nTO ORDER\nFOR CHRISTMAS", sub=SUB, id="14")),
 ("d12b", "tt", "grid", B, dict(hook="WHICH ONE\nARE YOU?", ids=["07", "11", "29", "32"])),
 ("d13a", "tt", "quote", B, dict(hook="3 DAYS LEFT\nTO ORDER\nFOR CHRISTMAS", sub=SUB, id="26")),
 ("d13b", "tt", "duo", B, dict(hook="MATCHING SHIRTS\nFOR YOUR\nSIBLING", ids=["32", "14"], title="ONE JUDGES. ONE STARES.")),
 ("d14a", "tt", "quote", B, dict(hook="2 DAYS LEFT\nTO ORDER\nFOR CHRISTMAS", sub=SUB, id="13")),
 ("d14b", "tt", "three", B, dict(hook="GIFTS FOR\nTHE DAD WHO'S\nDONE EXPLAINING", ids=["31", "20", "07"], labels=["HE'S SEEN IT ALL", "HE'S OUT OF PATIENCE", "HIS ANSWER IS NO"])),
 ("d15a", "tt", "quote", "LAST DAY FOR CHRISTMAS DELIVERY", dict(hook="TODAY IS\nTHE LAST DAY", sub="ORDER WITH EXPEDITED SHIPPING", id="29")),
 ("d15b", "tt", "quote", "LAST DAY FOR CHRISTMAS DELIVERY", dict(hook="LAST CALL:\nORDER TONIGHT", sub="EXPEDITED US SHIPPING", id="11")),
 ("d12", "ig", "three", B, dict(hook="STOCKING\nSTUFFERS FOR\nTHE GROUP CHAT", sub="3 THEY'LL ACTUALLY WEAR", ids=["05", "06", "24"], labels=["FOR THE ONE WHO FOUND OUT", "FOR THE ONE WHO'S SEEN IT ALL", "FOR THE ONE WHO NEEDS A DAY OFF"])),
 ("d13", "ig", "grid", B, dict(hook="WHICH ONE\nARE YOU?", ids=["09", "28", "30", "12"])),
 ("d14", "ig", "quote", B, dict(hook="2 DAYS LEFT\nTO ORDER\nFOR CHRISTMAS", sub=SUB, id="05")),
 ("d15", "ig", "quote", "LAST DAY FOR CHRISTMAS DELIVERY", dict(hook="TODAY IS\nTHE LAST DAY", sub="ORDER WITH EXPEDITED SHIPPING", id="04")),
]
if __name__ == "__main__":
    for name, ch, kind, banner, kw in JOBS:
        ids = kw.get("ids") or [kw["id"]]
        if ch == "tt": assert set(ids) <= H.CLEAN, name
        print(build(name, ch, kind, banner, **kw))
