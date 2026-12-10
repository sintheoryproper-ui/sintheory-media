import dec15_batch as D, holiday_videos as H, os, shutil
B = "SIN THEORY: WEAR YOUR OPINIONS"
JOBS = [
 ("ph16", "ig", "quote", B, dict(hook="WHAT I'M\nWEARING TO\nFAMILY DINNER", sub="NO, I WON'T BE CHANGING", id="32")),
 ("ph17", "ig", "grid", B, dict(hook="WHICH ONE ARE\nYOU AT THE\nOFFICE PARTY?", ids=["11", "31", "27", "29"])),
 ("ph18", "ig", "three", B, dict(hook="BUY YOURSELF\nSOMETHING\nHONEST", sub="YOU'VE EARNED IT. ALLEGEDLY.", ids=["06", "05", "13"], labels=["FOR SURVIVING THE NEWS", "FOR FINDING OUT", "FOR STAYING A DELIGHT"])),
]
os.makedirs("/mnt/user-data/outputs/posthol", exist_ok=True)
for name, ch, kind, banner, kw in JOBS:
    out = D.build(name, ch, kind, banner, **kw); shutil.copy(out, "/mnt/user-data/outputs/posthol/"); print(out)
