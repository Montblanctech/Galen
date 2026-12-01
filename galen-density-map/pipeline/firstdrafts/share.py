"""Galen First Drafts — link previews and search data (2026-11-11).

Makes the public pages travel well when shared and read well by search engines:
  1. docs/og-card.png: a 1200x630 share card (title, counts), drawn with Pillow.
  2. Open Graph and Twitter card tags in every public page's <head> (title and description from the page itself).
  3. JSON-LD on the front page (WebSite + Dataset for the drafts) and on the findings page (Dataset).
Idempotent: a page that already carries the tags gets them replaced, so changed counts reach every page (2026-11-11; before,
the old tags were kept). Called from landing.main() after the beacon.
"""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
DOCS = REPO / "docs"
SITE = "https://galenreader.com/"
CARD = "og-card.png"
MARK = "<!-- share tags -->"
# the block head_tags() writes, with the JSON-LD that may follow it
BLOCK = re.compile(re.escape(MARK) + r'.*?<link rel="canonical" href="[^"]*">(?:<script type="application/ld\+json">.*?</script>)?', re.S)


def draw_card(n_works: int, n_words: int, n_findings: int) -> None:
    """The share card in the site's own look (2026-12-01): leather ground, gold rule, the four covers on the right."""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), (34, 20, 12))
    bg = DOCS / "assets" / "img" / "leather.webp"
    if bg.exists():
        lb = Image.open(bg).convert("RGB").resize((W, H))
        img = Image.blend(img, lb, .55)
    d = ImageDraw.Draw(img)
    fonts = Path("C:/Windows/Fonts")
    serif = lambda s: ImageFont.truetype(str(fonts / "georgia.ttf"), s)
    serif_i = lambda s: ImageFont.truetype(str(fonts / "georgiai.ttf"), s)
    gold, cream = (201, 162, 74), (243, 234, 216)
    d.text((72, 92), "G A L E N   R E A D E R", font=serif(26), fill=gold)
    d.line([(72, 140), (232, 140)], fill=gold, width=2)
    d.text((72, 178), "The physician of Rome,", font=serif(62), fill=cream)
    d.text((72, 254), "in plain English.", font=serif_i(62), fill=gold)
    d.text((72, 368), f"{n_works} works of Galen, {n_words:,} words of Greek,", font=serif(30), fill=cream)
    d.text((72, 410), "free to read beside the Greek, and in four volumes.", font=serif(30), fill=cream)
    d.text((72, 528), SITE.split("//")[1].rstrip("/"), font=serif(28), fill=gold)
    for i, v in enumerate((1, 2, 3, 4)):   # the four volumes, two by two
        f = DOCS / "assets" / "img" / f"cover-{v}-sm.webp"
        if not f.exists():
            continue
        c = Image.open(f).convert("RGB").resize((150, 225))
        px, py = 800 + (i % 2) * 178, 78 + (i // 2) * 253
        sh = Image.new("RGBA", (190, 265), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([20, 24, 170, 249], fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        img.paste(sh, (px - 20, py - 16), sh)
        img.paste(c, (px, py))
    img.save(DOCS / CARD, optimize=True)


def head_tags(rel: str, title: str, desc: str) -> str:
    url = SITE + (rel[: -len("index.html")] if rel.endswith("index.html") else rel)
    e = lambda s: html.escape(s, quote=True)
    return (f'{MARK}<meta property="og:type" content="website"><meta property="og:site_name" content="Galen Reader">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{e(url)}"><meta property="og:image" content="{SITE}{CARD}">'
            f'<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}">'
            f'<meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{SITE}{CARD}">'
            f'<link rel="canonical" href="{e(url)}">')


def descriptions(F: dict) -> dict[str, str]:
    """Meta descriptions for the pages whose generators write none (2026-11-13 site audit). Before, these pages got the
    work-page fallback ("a machine first draft in English, with the Greek beside it"), which is wrong for a leaderboard
    or a term list, in link previews and search results. Numbers from facts.json."""
    lsj = (f" (LSJ-Gold {F['lsjgold.version']}: {F['lsjgold.loci']:,} relocated loci over {F['lsjgold.authors']} authors)"
           if all(k in F for k in ("lsjgold.version", "lsjgold.loci", "lsjgold.authors")) else "")
    ls = (f" ({F['lsgold.loci']:,} relocated loci over {F['lsgold.authors']} authors)" if all(k in F for k in ("lsgold.loci", "lsgold.authors")) else "")
    return {
        "lsj-gold/index.html": f"Leaderboard of Ancient Greek lemmatizers on the words the LSJ dictionary cites{lsj}. Open data, CC BY 4.0.",
        "lsj-gold/coverage.html": "LSJ coverage map: every work the Liddell-Scott-Jones dictionary cites, which of them have a free edition, and how many citations LSJ-Gold relocated in each.",
        "lsj-gold/failures.html": "LSJ-Gold failure catalogue: where the Dilemma and odyCy lemmatizers miss the LSJ headword, sorted into classes by mechanical rules.",
        "ls-gold/index.html": f"Leaderboard of Latin lemmatizers on the words Lewis & Short cites{ls}. Open data, CC BY-SA 4.0.",
        "galen-terms/index.html": "Galen Term Explorer: every word Galen's medical works over-use against the rest of Greek, with its LSJ entry, Dilemma headword and contexts.",
        "terms/index.html": "Term Explorer by author: the words Diophantus, John Philoponus and Philodemus over-use against the rest of Greek, with their LSJ entries.",
        "terms/tlg1595/index.html": "Philodemus Term Explorer: the words Philodemus over-uses against the rest of Greek, with LSJ tier and Dilemma headword.",
        "terms/tlg2039/index.html": "Diophantus Term Explorer: the words Diophantus over-uses against the rest of Greek, with LSJ tier and Dilemma headword.",
        "terms/tlg4015/index.html": "John Philoponus Term Explorer: the words Philoponus over-uses against the rest of Greek, with LSJ tier and Dilemma headword.",
    }


def jsonld(obj: dict) -> str:
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


def apply(n_works: int, n_words: int, n_findings: int, not_public: set[str], facts: dict | None = None) -> int:
    draw_card(n_works, n_words, n_findings)
    known = descriptions(facts or {})
    author = {"@type": "Person", "name": "William Pepperman"}
    ld = {
        "index.html": jsonld({"@context": "https://schema.org", "@graph": [
            {"@type": "WebSite", "name": "Galen Reader", "url": SITE},
            {"@type": "Dataset", "name": "Galen First Drafts", "url": SITE + "first-drafts/", "creator": author,
             "description": f"Machine translations into English of {n_works} works of Galen, {n_words:,} words of Greek, "
                            "each with two independent renderings, the Greek, and machine checks; not yet reviewed by a scholar.",
             "license": "https://creativecommons.org/licenses/by-sa/4.0/", "inLanguage": ["en", "grc"],
             "isAccessibleForFree": True, "keywords": ["Galen", "ancient medicine", "Ancient Greek", "translation", "history of medicine"]}]}),
        "findings/index.html": jsonld({"@context": "https://schema.org", "@type": "Dataset", "name": "What the texts say: findings from the Galen Reader translations",
                                       "url": SITE + "findings/", "creator": author, "isAccessibleForFree": True,
                                       "description": f"{n_findings} items catalogued from the drafts: people, lost authors and books, recipes, cases, "
                                                      "prices and measures, each linked to its passage, with an attestation check of every lost work.",
                                       "keywords": ["Galen", "lost works", "ancient pharmacology", "Roman medicine"]}),
    }
    n = 0
    for f in DOCS.rglob("*.html"):
        rel = f.relative_to(DOCS).as_posix()
        if rel.split("/")[0] in not_public or rel.startswith("google"):
            continue
        t = f.read_text(encoding="utf-8")
        if "</head>" not in t:
            continue
        t = BLOCK.sub("", t)
        m = re.search(r"<title>(.*?)</title>", t, re.S)
        title = html.unescape(m.group(1)).strip() if m else "Galen Reader"
        m = re.search(r'<meta name=["\']?description["\']? content="([^"]*)"', t)
        own = ""
        if m:
            desc = html.unescape(m.group(1))
        else:
            # the page's generator wrote no description: supply one inside the share block, so a rerun replaces it
            # (search engines read the meta description, not og:description)
            desc = known.get(rel) or f"{title}. Galen Reader: Galen of Pergamon in English, with data and tools for Ancient Greek."
            own = f'<meta name=description content="{html.escape(desc, quote=True)}">'
        add = head_tags(rel, title, desc).replace(MARK, MARK + own, 1) + ld.get(rel, "")
        f.write_text(t.replace("</head>", add + "</head>", 1), encoding="utf-8")
        n += 1
    return n
