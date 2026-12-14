#!/usr/bin/env python3
"""
Erzeugt aus posts.json:
  - blog/<slug>.html   eine eigene Seite pro Artikel (mit Titel, Beschreibung, Social-Vorschau)
  - images/og/<slug>.jpg   Vorschaubild (1200 px) fürs Teilen
  - sitemap.xml und robots.txt

Aufruf (im Repo-Hauptordner), nach jeder Änderung an posts.json:
    python3 tools/build_posts.py
"""
import html
import json
import re
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://amio.coffee"
OUT = ROOT / "blog"
OG = ROOT / "images" / "og"


def esc(s):
    return html.escape(s, quote=False)


def attr(s):
    return html.escape(s, quote=True)


def paragraphs(text):
    return "".join(f"<p>{esc(p)}</p>" for p in text.split("\n\n"))


def reading_time(post):
    words = " ".join([post["intro"]] + [c["text"] for c in post["content"]]).split()
    return max(1, round(len(words) / 200))


def month_year(date):
    y, m, _ = date.split("-")
    names = ["January", "February", "March", "April", "May", "June", "July",
             "August", "September", "October", "November", "December"]
    return f"{names[int(m) - 1]} {y}"


def is_portrait(rel):
    try:
        with Image.open(ROOT / rel) as im:
            return im.height > im.width
    except Exception:
        return False


def make_og(post):
    src = ROOT / post["image"]
    dst = OG / f"{post['slug']}.jpg"
    OG.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im = ImageOps.fit(im, (1200, 630), Image.LANCZOS,
                          centering=(0.5, 0.5))
        im.save(dst, "JPEG", quality=82, optimize=True)
    return f"{BASE}/images/og/{dst.name}"


def render(post):
    slug = post["slug"]
    url = f"{BASE}/blog/{slug}.html"
    og_image = make_og(post)
    desc = post["excerpt"]
    mins = reading_time(post)
    tags = "".join(f'<span class="blog-tag">{esc(t)}</span>' for t in post.get("tags", [])[:3])
    pos = f' style="object-position: {attr(post["imagePosition"])};"' if post.get("imagePosition") else ""

    entries = []
    for item in post["content"]:
        cls = "image-blog portrait" if is_portrait(item["image"]) else "image-blog"
        entries.append(f"""
      <div class="cafe-entry">
        <h2>{esc(item['subtitle'])}</h2>
        <img src="/{attr(item['image'])}" alt="{attr(item.get('imageAlt', item['subtitle']))}" class="{cls}" loading="lazy">
        <div class="blog-text">{paragraphs(item['text'])}</div>
      </div>""")

    ld = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": post["title"],
        "description": desc,
        "image": og_image,
        "datePublished": post["date"],
        "author": {"@type": "Person", "name": "Tobias"},
        "publisher": {"@type": "Organization", "name": "amio coffee", "url": BASE},
        "mainEntityOfPage": url,
    }

    return f"""<!DOCTYPE html>
<html lang="en">

<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(post['title'])} – amio coffee</title>
  <meta name="description" content="{attr(desc)}">
  <meta name="author" content="Tobias">
  <link rel="canonical" href="{url}">
  <meta property="og:title" content="{attr(post['title'])}">
  <meta property="og:description" content="{attr(desc)}">
  <meta property="og:image" content="{og_image}">
  <meta property="og:url" content="{url}">
  <meta property="og:type" content="article">
  <meta property="article:published_time" content="{post['date']}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{attr(post['title'])}">
  <meta name="twitter:description" content="{attr(desc)}">
  <meta name="twitter:image" content="{og_image}">
  <link rel="icon" href="/images/amio-logo-navbar.svg" type="image/svg+xml">
  <link rel="stylesheet" href="/vendor/bootstrap/bootstrap.min.css">
  <link rel="stylesheet" href="/styles.css">
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>

<body>

  <nav class="navbar custom-nav sticky-top">
    <div class="container-fluid px-4">
      <a class="navbar-brand" href="/index.html">
        <img src="/images/amio-logo-navbar.svg" alt="amio coffee Logo" width="70" height="70" class="d-inline-block">
      </a>
      <a class="nav-back" href="/index.html#Blog">&larr; All articles</a>
    </div>
  </nav>

  <main class="article-page">
    <article class="blog-container">
      <img src="/{attr(post['image'])}" alt="{attr(post.get('imageAlt', post['title']))}" class="image-blog article-hero"{pos}>
      <div class="article-body">
        <h1>{esc(post['title'])}</h1>
        <div class="blog-meta">
          <span>📅 {month_year(post['date'])}</span>
          <span>☕ {mins} min read</span>
        </div>
        <div class="article-tags">{tags}</div>
        <div class="blog-text article-intro">{paragraphs(post['intro'])}</div>
        {''.join(entries)}
      </div>
    </article>
  </main>

  <footer id="footer">
    <div class="container-fluid section">
      <a class="social-media" href="/index.html">Home</a>
      <a class="social-media" href="/datenschutz.html">Datenschutz</a>
      <a class="social-media" href="/impressum.html">Impressum</a>
      <p>&copy; 2026 amio coffee</p>
    </div>
  </footer>

</body>
</html>
"""


def main():
    posts = json.loads((ROOT / "posts.json").read_text(encoding="utf-8"))
    posts.sort(key=lambda p: p["date"], reverse=True)
    slugs = [p["slug"] for p in posts]
    assert len(slugs) == len(set(slugs)), "slug muss eindeutig sein"
    for s in slugs:
        assert re.fullmatch(r"[a-z0-9-]+", s), f"ungültiger slug: {s}"

    OUT.mkdir(exist_ok=True)
    keep = {f"{s}.html" for s in slugs}
    for old in OUT.glob("*.html"):
        if old.name not in keep:
            old.unlink()
    for p in posts:
        (OUT / f"{p['slug']}.html").write_text(render(p), encoding="utf-8")
        print("blog/" + p["slug"] + ".html")

    urls = [f"  <url><loc>{BASE}/</loc><lastmod>{posts[0]['date']}</lastmod></url>"]
    urls += [f"  <url><loc>{BASE}/blog/{p['slug']}.html</loc><lastmod>{p['date']}</lastmod></url>" for p in posts]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n",
        encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    print("sitemap.xml, robots.txt")


if __name__ == "__main__":
    main()
