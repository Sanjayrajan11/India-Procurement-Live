"""Premium dark backgrounds from the existing page backgrounds (same panel geometry, so every
visual stays aligned). Light areas are remapped to a navy/graphite scale, dark text becomes light,
accent hues are kept, existing dark insight panels are left as they are. Sidebar lower block is
rebuilt for the category selector / illustration; static pages get their scene baked in."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

SRC = "/mnt/user-data/uploads/Documents/india-procurement-live/pbip/India_Procurement_Monitor.Report/StaticResources/RegisteredResources/"
OUT = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/outputs/premium/backgrounds"
SCN = sys.argv[2] if len(sys.argv) > 2 else "/home/claude/premium/scenes"
os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(F + "Inter-%s.otf" % w, s)

PAGES = {  # source -> (output, mode, scene, label, caption lines)
    "bg_wb_live.png": ("pbg_wb_live.png", "dyn", None, "CATEGORY FOCUS", None),
    "bg_wb_opp.png": ("pbg_wb_opp.png", "dyn", None, "CATEGORY FOCUS", None),
    "bg_wb_sup.png": ("pbg_wb_sup.png", "dyn", None, "CATEGORY FOCUS", None),
    "bg_wb_health.png": ("pbg_wb_health.png", "static", "datahub", "DATA PIPELINE", ["World Bank API > GitHub Actions", "> CSV in repo > Power BI model"]),
    "bg_overview20100216182103015.png": ("pbg_overview.png", "static", "ecosystem", "HISTORICAL SNAPSHOT", ["Works, goods and services", "awarded on the CPPP portal"]),
    "bg_review7648718194797602.png": ("pbg_review.png", "static", "review", "REVIEW DESK", ["Signals to examine,", "not findings of wrongdoing"]),
    "bg_detail21270999425228898.png": ("pbg_detail.png", "static", "review", "ORGANISATION REVIEW", ["Privacy-safe aggregates,", "suppliers shown as rank codes"]),
    "bg_method9196821907170717.png": ("pbg_method.png", "static", "datahub", "HOW IT IS BUILT", ["Public sources, scripted", "cleaning, tested refresh"]),
}
PATCH = {"bg_wb_health.png": [
    ((593, 230, 800, 252), ["GitHub Actions, hourly cron"], 14),
    ((341, 727, 1070, 772), ["Hourly cron (GitHub Actions, best-effort): downloads every India notice and",
                             "award from World Bank Finances One, page by page, with retries."], 16)]}
WB = {"bg_wb_live.png", "bg_wb_opp.png", "bg_wb_sup.png", "bg_wb_health.png"}

XP = np.array([0.0, 0.12, 0.30, 0.50, 0.75, 0.86, 0.90, 0.95, 1.0])
YP = np.array([0.93, 0.90, 0.80, 0.70, 0.36, 0.12, 0.055, 0.07, 0.145])
TINT = np.array([0.008, 0.036, 0.09])


def remap_main(a, keep):
    rgb = a[..., :3] / 255.0
    mx, mn = rgb.max(-1), rgb.min(-1)
    L = (mx + mn) / 2
    chroma = mx - mn
    L2 = np.interp(L, XP, YP)
    c = rgb - L[..., None]
    pastel = (L > 0.74) & (chroma > 0.07)
    L2 = np.where(pastel, 0.23, L2)
    s = np.where(pastel, 2.2, 1.0)[..., None]
    out = L2[..., None] + c * s
    low = (chroma < 0.06)[..., None]
    out = out + np.where(low, TINT * (1.2 - L2[..., None]), 0)
    out = np.clip(out, 0, 1)
    res = a.copy().astype(float)
    res[..., :3] = np.where(keep[..., None], rgb, out) * 255
    return res


def darken_chrome(a, region):
    rgb = a[..., :3] / 255.0
    mx, mn = rgb.max(-1), rgb.min(-1)
    L = (mx + mn) / 2
    f = np.where(L < 0.62, 0.62, 1.0)[..., None]
    out = np.clip(rgb * f + np.array([0.0, 0.012, 0.03]) * (L < 0.62)[..., None], 0, 1)
    a[..., :3] = np.where(region[..., None], out * 255, a[..., :3])
    return a


def pill(d, x, y, text):
    f = font("Medium", 17)
    w = d.textlength(text, font=f) + 58
    d.rounded_rectangle((x, y, x + w, y + 42), 21, fill=(255, 255, 255, 18), outline=(125, 211, 252, 110), width=1)
    d.ellipse((x + 18, y + 15, x + 30, y + 27), fill=(34, 211, 238, 255))
    d.text((x + 40, y + 10), text, font=f, fill=(241, 245, 249, 255))
    return w


def build(src, spec):
    out_name, mode, scene, label, cap = spec
    im = Image.open(SRC + src).convert("RGBA")
    a = np.array(im).astype(float)
    Hh, Ww = a.shape[:2]
    yy, xx = np.mgrid[0:Hh, 0:Ww]
    main = (xx >= 271) & (yy >= 119)
    # keep existing dark insight panels (big dark regions, holes filled = their text too)
    rgb = a[..., :3] / 255.0
    L = (rgb.max(-1) + rgb.min(-1)) / 2
    dark = (L < 0.32) & main
    lab, n = ndimage.label(dark)
    sizes = ndimage.sum(dark, lab, range(1, n + 1))
    big = np.isin(lab, [i + 1 for i, s_ in enumerate(sizes) if s_ > 20000])
    keep = ndimage.binary_fill_holes(big)
    a = remap_main(a, keep | ~main)
    a = darken_chrome(a, ~main)
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    # rebuild sidebar block below the page navigator
    bottom = 1080 if src in WB else 965
    for y in range(512, bottom):
        c = im.getpixel((6, y))
        d.line([(0, y), (269, y)], fill=c)
    if src in WB:                                   # accurate header pills and footer
        for x in range(1290, 1915):
            top, bot = np.array(im.getpixel((x, 24))[:3]), np.array(im.getpixel((x, 100))[:3])
            for y in range(28, 98):
                t = (y - 24) / 76.0
                d.point((x, y), fill=tuple(int(v) for v in (top * (1 - t) + bot * t)) + (255,))
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        w2 = d.textlength("World Bank-financed, India", font=font("Medium", 17)) + 58
        w1 = d.textlength("Source checked by GitHub Actions", font=font("Medium", 17)) + 58
        pill(d, 1895 - w2, 40, "World Bank-financed, India")
        pill(d, 1895 - w2 - 14 - w1, 40, "Source checked by GitHub Actions")
        fs = font("Regular", 13)
        for i, t in enumerate(["Source: World Bank Finances One", "DS00979 notices, DS00005 awards",
                               "CC BY 4.0, filtered to India", "GitHub Actions, hourly cron"]):
            d.text((26, 975 + i * 18), t, font=fs, fill=(148, 163, 184, 255))
        im = Image.alpha_composite(im, ov)
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.text((26, 522), label, font=font("SemiBold", 14), fill=(125, 211, 252, 255))
    d.line([(26, 544), (246, 544)] if mode == "static" else [(26, 600), (26, 600)], fill=(56, 189, 248, 60))
    top = 598 if mode == "dyn" else 556
    d.rounded_rectangle((14, top, 256, top + 286), 14, fill=(17, 28, 54, 255), outline=(34, 211, 238, 70), width=1)
    im = Image.alpha_composite(im, ov)
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((40, top + 120, 230, top + 230), fill=(34, 211, 238, 40))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(28)))
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    if mode == "static":
        sc = Image.open(os.path.join(SCN, scene + ".png")).convert("RGBA").resize((230, 207), Image.LANCZOS)
        ov.alpha_composite(sc, (20, top + 6))
        for i, t in enumerate(cap):
            d.text((26, top + 218 + i * 20), t, font=font("Medium", 14), fill=(226, 232, 240, 255))
    d.text((26, top + 292), "Illustration only, not data", font=font("Regular", 12), fill=(148, 163, 184, 255))
    im = Image.alpha_composite(im, ov)
    for (box, lines, size) in PATCH.get(src, []):       # correct outdated baked text
        d = ImageDraw.Draw(im)
        c = im.getpixel((box[0] - 6, box[1] + 2))
        d.rectangle(box, fill=c)
        for i, t in enumerate(lines):
            d.text((box[0], box[1] + i * 22), t, font=font("Regular", size), fill=(214, 222, 234, 255) if size > 14 else (148, 163, 184, 255))
    im.convert("RGB").save(os.path.join(OUT, out_name), optimize=True)
    return out_name


if __name__ == "__main__":
    for s, spec in PAGES.items():
        print(build(s, spec))
