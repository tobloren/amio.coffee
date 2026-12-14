# amio.coffee

Kaffee-Reiseblog von Tobias – statische Seite, gehostet über GitHub und Cloudflare.

## Struktur

| Datei / Ordner | Inhalt |
|---|---|
| `index.html` | Startseite (Hero, Blog, About) |
| `main.js` | Lädt `posts.json`, baut die Blogkarten, Auf-/Zuklappen, Back-to-top |
| `posts.json` | Alle Blogartikel (Inhalt, Bilder, Tags) |
| `styles.css` | Komplettes Design |
| `impressum.html`, `datenschutz.html` | Rechtliche Seiten |
| `images/` | Fotos als `.webp` (Originale liegen nicht im Repo, nur lokal aufbewahren), `og/` = Vorschaubilder fürs Teilen |
| `fonts/`, `vendor/` | Lokal gehostete Schriften und Bootstrap (kein Abruf bei Drittanbietern) |
| `tools/optimize_images.py` | Verkleinert Fotos und wandelt sie in WebP um |
| `tools/build_posts.py` | Erzeugt aus `posts.json` die Artikelseiten in `blog/`, Vorschaubilder in `images/og/`, `sitemap.xml` und `robots.txt` |
| `blog/` | Eine eigene Seite pro Artikel (wird automatisch erzeugt, nicht von Hand ändern) |

## Neuen Artikel hinzufügen

1. Fotos als JPG/JPEG vorübergehend in `images/` legen (nach der Umwandlung nur lokal aufbewahren, nicht committen).
2. Bilder optimieren (im Repo-Hauptordner):
   ```
   pip3 install Pillow
   python3 tools/optimize_images.py --update-refs
   ```
   Das erzeugt `.webp`-Dateien und stellt die Verweise in `posts.json` auf WebP um.
3. In `posts.json` einen neuen Eintrag **ganz oben** ergänzen. Die Seite sortiert nach `date`.
   Pflichtfelder: `city` (eindeutig, ohne Leerzeichen), `slug`, `title`, `date` (`JJJJ-MM-TT`), `country`,
   `tags`, `image`, `imageAlt`, `excerpt`, `intro`, `content`.
   Jeder Eintrag in `content` hat `subtitle`, `image`, `imageAlt` und `text`.
   Absätze werden mit `\n\n` getrennt.
4. Optional: `imagePosition` (z. B. `"50% 52%"`) legt den Bildausschnitt des Titelbilds fest.
5. Artikelseiten, Sitemap und Vorschaubilder neu erzeugen:
   ```
   python3 tools/build_posts.py
   ```
6. Committen und pushen (inklusive der neuen Dateien in `blog/`, `images/og/` und `sitemap.xml`). Die Seite aktualisiert sich nach ein bis zwei Minuten. 

## Lokal ansehen

```
python3 -m http.server 8000
```

Dann `http://localhost:8000` öffnen (nötig, weil `posts.json` per `fetch` geladen wird).
