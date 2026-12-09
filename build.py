#!/usr/bin/env python3
"""Generator strony zenbliski.pl.

Czyta strukturę z content/site.json, teksty z content/teksty/ i manifesty
zdjęć z docs/zdjecia/<ścieżka>/index.json, a zapisuje gotowe pliki HTML
do docs/ (to ten katalog publikuje GitHub Pages). Zapisuje też docs/szukaj.json,
czyli spis tekstów dla wyszukiwarki na stronie głównej.

Użycie:  python3 build.py
Wymaga tylko biblioteki standardowej Pythona 3.9+.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import time
import re
import shutil
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
OUT = ROOT / "docs"
PHOTOS = OUT / "zdjecia"
# Katalogi w docs/, których generator nigdy nie usuwa ani nie nadpisuje.
KEEP = {"assets", "zdjecia", ".nojekyll", "CNAME"}


UNITS = {
    "zdjęcie": ("zdjęcie", "zdjęcia", "zdjęć"),
    "strona": ("strona", "strony", "stron"),
}


# ---------------------------------------------------------------- pomocnicze

def asset(name: str) -> str:
    """Adres pliku z assets/ z sumą kontrolną, żeby po zmianie stylów lub skryptu
    przeglądarki (zwłaszcza w telefonach) nie pokazywały starej wersji z pamięci."""
    digest = hashlib.sha1((OUT / "assets" / name).read_bytes()).hexdigest()[:8]
    return f"assets/{name}?v={digest}"


def title_html(text: str) -> str:
    """Tytuł do HTML: oznaczenia z łącznikiem (FF-1S, AD-1, MG-1) nie łamią się w połowie."""
    return re.sub(r"(\S+-\S+)", r'<span class="nobr">\1</span>', escape(text))


def plural(n: int, one: str, few: str, many: str) -> str:
    """Polska odmiana: 1 galeria, 2 galerie, 5 galerii, 22 galerie."""
    if n == 1:
        word = one
    elif n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        word = few
    else:
        word = many
    return f"{n} {word}"


class Node:
    def __init__(self, data: dict, parent: "Node | None" = None):
        self.data = data
        self.parent = parent
        self.slug: str = data["slug"]
        self.title: str = data["title"]
        self.kind: str = data.get("kind", "gallery")
        self.lead: str = data.get("lead", "")
        self.plate: list = data.get("plate", [])
        self.children = [Node(c, self) for c in data.get("children", [])]

    # ścieżka względem katalogu docs/, np. "analogowe/nikon-fa-ilford-hp5-plus"
    @property
    def path(self) -> str:
        return f"{self.parent.path}/{self.slug}" if self.parent else self.slug

    @property
    def depth(self) -> int:
        return self.path.count("/") + 1

    @property
    def top(self) -> "Node":
        return self.parent.top if self.parent else self

    @property
    def locked(self) -> bool:
        """Galeria na hasło: zdjęcia i ich lista leżą zaszyfrowane (patrz tools/vault.py)."""
        return (PHOTOS / self.path / "lock.json").exists()

    @property
    def is_section(self) -> bool:
        """Sejf: dział na hasło z galeriami w środku (tools/sejf.py). Lista galerii jest zaszyfrowana."""
        lock = PHOTOS / self.path / "lock.json"
        return lock.exists() and bool(json.loads(lock.read_text(encoding="utf-8")).get("section"))

    @property
    def vault_children(self) -> list[str]:
        """Adresy galerii w sejfie (neutralne: galeria-1, galeria-2…); tytuły zna tylko przeglądarka po haśle."""
        if not self.is_section:
            return []
        return sorted((p.name for p in (PHOTOS / self.path).iterdir()
                       if p.is_dir() and (p / "lock.json").exists()),
                      key=lambda s: (len(s), s))

    @property
    def manifest(self) -> list[dict]:
        manifest = PHOTOS / self.path / "index.json"
        if not manifest.exists():
            return []
        return json.loads(manifest.read_text(encoding="utf-8"))

    @property
    def photos(self) -> list[dict]:
        # "cover_only": true – zdjęcia tego wpisu służą tylko za okładkę na liście działów
        # (np. dział tekstowy Artykuły – blog); nie ma ich w galerii, licznikach ani wyszukiwarce.
        return [] if self.data.get("cover_only") else self.manifest

    @property
    def body(self) -> str:
        f = CONTENT / "teksty" / (self.path.replace("/", "--") + ".html")
        return f.read_text(encoding="utf-8").strip() if f.exists() else ""

    def cover(self) -> tuple["Node", dict] | None:
        """Zdjęcie okładkowe: własne (pole "cover" albo pierwsze) lub pierwsze z podstron."""
        photos = self.manifest
        if photos:
            wanted = self.data.get("cover")
            for p in photos:
                # Porównujemy bez rozszerzenia, żeby zmiana formatu pliku nie gubiła okładki.
                if wanted and Path(p["file"]).stem == Path(wanted).stem:
                    return self, p
            return self, photos[0]
        for child in self.children:
            found = child.cover()
            if found:
                return found
        return None

    def has_content(self) -> bool:
        """Czy jest tu cokolwiek do obejrzenia: zdjęcia, tekst, galeria na hasło albo pełne podstrony."""
        if self.kind == "timeline":
            return True
        return bool(self.photos or self.body or self.locked or any(c.has_content() for c in self.children))

    def count_label(self) -> str:
        # "meta" w site.json zastępuje wyliczony podpis pod tytułem ("" = bez podpisu).
        if "meta" in self.data:
            return self.data["meta"]
        if self.kind == "timeline":
            return self.data.get("_meta", "")
        # Dział z samymi pustymi podstronami (np. świeżo założony) nie udaje, że ma „2 wpisy”.
        if self.children and not self.has_content():
            return "w przygotowaniu"
        if self.children:
            kinds = {c.kind for c in self.children}
            n = len(self.children)
            if any(c.children for c in self.children):
                return plural(n, "dział", "działy", "działów")
            if kinds == {"gallery"}:
                return plural(n, "galeria", "galerie", "galerii")
            if kinds == {"text"}:
                return plural(n, "wpis", "wpisy", "wpisów")
            return plural(n, "pozycja", "pozycje", "pozycji")
        if self.locked:
            return "na hasło"
        n = len(self.photos)
        if n:
            # "unit": "strona" dla skanów prospektów i instrukcji (8 stron zamiast 8 zdjęć).
            forms = UNITS.get(self.data.get("unit", "zdjęcie"), UNITS["zdjęcie"])
            return plural(n, *forms)
        if self.body:
            return ""
        return "w przygotowaniu"


# ------------------------------------------------------------------ szablony

def cover_image(node: "Node | None", sections: list["Node"] | None = None) -> tuple[str, int, int] | None:
    """Okładka strony jako pełny adres (do podglądu linku na Facebooku, w Messengerze itp.)."""
    found = node.cover() if node is not None else None
    if found is None and node is None and sections:
        for s in sections:
            found = s.cover()
            if found:
                break
    if not found:
        return None
    owner, p = found
    if owner.locked:
        return None
    crop = owner.data.get("cover_crop")
    if crop:
        p = {"mini": crop["file"], "file": crop["file"], "mw": crop["w"], "mh": crop["h"]}
    base = photo_base(owner.path, "")
    if not base.startswith("http"):
        base = site_url(base)
    return f"{base}mini/{p.get('mini', p['file'])}", p["mw"], p["mh"]


def site_url(path: str = "") -> str:
    """Pełny adres strony, np. https://zenbliski.pl/kolekcja/ (do mapy strony, RSS i podglądów linków)."""
    return SITE.get("site_url", "").rstrip("/") + "/" + path.lstrip("/")


def head(site: dict, title: str, description: str, prefix: str,
         path: str | None = None, image: tuple[str, int, int] | None = None) -> str:
    robots = '<meta name="robots" content="noindex">\n' if site.get("noindex") else ""
    social = ""
    if site.get("site_url"):
        if path is not None:
            url = escape(site_url(path), quote=True)
            social += f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n'
        social += f'<meta property="og:description" content="{escape(description, quote=True)}">\n'
        if image:
            social += (f'<meta property="og:image" content="{escape(image[0], quote=True)}">\n'
                       f'<meta property="og:image:width" content="{image[1]}">\n'
                       f'<meta property="og:image:height" content="{image[2]}">\n'
                       '<meta name="twitter:card" content="summary_large_image">\n')
        social += (f'<link rel="alternate" type="application/rss+xml" title="{escape(site["title"], quote=True)} – nowe galerie" '
                   f'href="{prefix}nowosci.xml">\n')
        if site.get("google_verification"):
            social += f'<meta name="google-site-verification" content="{escape(site["google_verification"], quote=True)}">\n'

    return f"""<!doctype html>
<html lang="{site['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description, quote=True)}">
{robots}<meta property="og:title" content="{escape(title, quote=True)}">
<meta property="og:site_name" content="{escape(site['title'], quote=True)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pl_PL">
{social}<meta name="theme-color" content="#151412">
<link rel="preload" href="{prefix}assets/fonts/playfair-display-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{prefix}{asset('style.css')}">
<script>document.documentElement.classList.add("js")</script>
</head>
"""


def header(site: dict, sections: list[Node], prefix: str, current: Node | None, home: bool) -> str:
    items = []
    for s in sections:
        attrs = ""
        if current is not None and current.top is s:
            attrs = ' aria-current="page"' if current is s else ' class="is-current"'
        items.append(f'<li><a href="{prefix}{s.path}/"{attrs}>{escape(s.title)}</a></li>')
    brand_cls = "brand brand--hidden" if home else "brand"
    brand_cur = ' aria-current="page"' if home else ""
    # Małe logo FotoHobby w kole nad nazwą strony; na stronie głównej jest duże logo, więc tu go nie ma.
    brand_logo = "" if home else (f'<img class="brand__logo" src="{prefix}{asset("fotohobby-kolo.webp")}" '
                                  'width="192" height="192" alt="">')
    return f"""<body>
<a class="skip" href="#tresc">Przejdź do treści</a>
<header class="top">
  <a class="{brand_cls}" href="{prefix or './'}"{brand_cur}>{brand_logo}<span class="brand__name">{escape(site['title'])}</span></a>
  <nav class="nav" aria-label="Działy">
    <button class="nav__toggle" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
    <ul id="menu">
      {chr(10).join('      ' + i for i in items).strip()}
    </ul>
  </nav>
</header>
"""


def footer(site: dict, prefix: str) -> str:
    # Licznik odwiedzin GoatCounter (bez ciasteczek, statystyki widzi tylko właściciel). Jedyny zewnętrzny skrypt.
    gc = site.get("goatcounter")
    counter = (f'\n<script data-goatcounter="{escape(gc, quote=True)}" async src="https://gc.zgo.at/count.js"></script>'
               if gc else "")
    contact = f' <span aria-hidden="true">·</span> <a href="{prefix}kontakt/">Kontakt</a>' if site.get("contact") else ""
    return f"""<footer class="foot">
  <p>{escape(site['footer'])}{contact}</p>
</footer>
<script src="{prefix}{asset('site.js')}" defer></script>{counter}
</body>
</html>
"""


SITE: dict = {}  # site.json, ustawiane w main(); potrzebne w photo_base


def photo_base(path: str, prefix: str) -> str:
    """Adres katalogu ze zdjęciami galerii. Działy z "external_photos" w site.json
    (obecnie Materiały reklamowe) mają pliki zdjęć w osobnym repozytorium pod własną
    subdomeną; manifest index.json zostaje tutaj, w docs/zdjecia."""
    for ext in SITE.get("external_photos", []):
        if path == ext["path"] or path.startswith(ext["path"] + "/"):
            return f'{ext["url"]}{path}/'
    return f"{prefix}zdjecia/{path}/"


def frame(node: Node, prefix: str, heading: str = "h2") -> str:
    """Kadr prowadzący do działu lub galerii: okładka, tytuł, liczba pozycji."""
    cover = node.cover()
    if cover:
        owner, p = cover
        # "cover_crop": osobny, przycięty plik okładki w mini/ (spoza galerii), np. gdy aparat
        # zajmuje mały fragment zdjęcia i samo przesunięcie kadru (cover_pos) nie wystarcza.
        crop = owner.data.get("cover_crop")
        if crop:
            p = {"mini": crop["file"], "file": crop["file"], "mw": crop["w"], "mh": crop["h"]}
        src = f"{photo_base(owner.path, prefix)}mini/{p.get('mini', p['file'])}"
        # "cover_pos" przesuwa kadr okładki (CSS object-position), np. "50% 20%".
        pos = owner.data.get("cover_pos")
        pos_attr = f' style="object-position:{escape(pos, quote=True)}"' if pos else ""
        view = (f'<img src="{src}" width="{p["mw"]}" height="{p["mh"]}" '
                f'alt="" loading="lazy" decoding="async"{pos_attr}>')
        cls = "frame"
    else:
        view = ""
        cls = "frame frame--empty"
    meta = node.count_label()
    meta_html = f'\n  <span class="frame__meta">{escape(meta)}</span>' if meta else ""
    return f"""<a class="{cls}" href="{prefix}{node.path}/">
  <span class="frame__view">{view}</span>
  <{heading} class="frame__title">{title_html(node.title)}</{heading}>{meta_html}
</a>"""


def photo_grid(node: Node, prefix: str) -> str:
    photos = node.photos
    # Przy dwóch-trzech zdjęciach rząd wypełnia całą szerokość zamiast zostawiać pustą przestrzeń.
    # Od czterech zdjęć galeria układa się zwykle w dwa rzędy; wtedy samotne zdjęcie w drugim
    # rzędzie rozciągało się na pół strony, więc traktujemy ją jak zwykłą galerię.
    cls = "photos photos--few" if len(photos) <= 3 else "photos"
    out = [f'<div class="{cls}" data-lightbox>']
    for p in photos:
        base = photo_base(node.path, prefix)
        ratio = round(p["w"] / p["h"], 4)
        caption = p.get("caption", "")
        alt = caption or node.title
        cap_attr = f' data-caption="{escape(caption, quote=True)}"' if caption else ""
        out.append(
            f'  <a href="{base}{p["file"]}" style="--r:{ratio}" data-w="{p["w"]}" data-h="{p["h"]}"{cap_attr}>'
            f'<img src="{base}mini/{p.get("mini", p["file"])}" width="{p["mw"]}" height="{p["mh"]}" '
            f'alt="{escape(alt, quote=True)}" loading="lazy" decoding="async"></a>'
        )
    out.append("</div>")
    return "\n".join(out)


def vault_form(node: Node, prefix: str, mode: str = "gallery") -> str:
    """Formularz hasła i pusta siatka, którą site.js wypełnia po odszyfrowaniu.
    mode: "gallery" – zwykła galeria na hasło, "section" – sejf (lista galerii),
    "child" – galeria w sejfie (klucz z sejfu, hasło tylko gdy wchodzi się tu bezpośrednio)."""
    base = f"{prefix}zdjecia/{node.path}/"
    extra = ""
    if mode == "child":
        extra = f' data-parent="{prefix}zdjecia/{node.parent.path}/" data-slug="{escape(node.slug, quote=True)}"'
    lead = ("Ten dział jest dostępny na hasło. Po jego wpisaniu galerie w środku otwierają się już bez pytania."
            if mode == "section" else "Ta galeria jest dostępna na hasło.")
    shelf = '\n<section class="shelf" aria-label="Galerie" data-vault-list hidden></section>' if mode == "section" else ""
    return f"""<div class="vault" data-vault="{base}" data-mode="{mode}"{extra} data-title="{escape(node.title, quote=True)}">
  <form class="vault__form" autocomplete="off">
    <p class="vault__lead">{lead}</p>
    <label for="haslo">Hasło</label>
    <input id="haslo" name="haslo" type="password" required autocapitalize="none" autocorrect="off" spellcheck="false" autocomplete="off">
    <label class="vault__show"><input id="pokaz-haslo" type="checkbox"> Pokaż hasło</label>
    <button type="submit">Otwórz galerię</button>
    <p class="vault__msg" role="alert" hidden></p>
  </form>
  <noscript><p class="vault__msg">Do otwarcia tej galerii potrzebna jest przeglądarka z włączoną obsługą JavaScript.</p></noscript>
</div>{shelf}
<div class="photos" data-lightbox hidden></div>"""


def empty_state(text: str) -> str:
    return f'<div class="empty"><p>{escape(text)}</p></div>'


def breadcrumb(node: Node, prefix: str) -> str:
    if not node.parent:
        return ""
    trail, n = [], node.parent
    while n:
        trail.append(n)
        n = n.parent
    links = "".join(
        f'<li><a href="{prefix}{t.path}/">{escape(t.title)}</a></li>' for t in reversed(trail)
    )
    return f'<nav class="crumbs" aria-label="Ścieżka"><ol>{links}</ol></nav>\n'


def siblings_nav(node: Node, prefix: str) -> str:
    if not node.parent:
        return ""
    sibs = node.parent.children
    i = sibs.index(node)
    prev_ = sibs[i - 1] if i > 0 else None
    next_ = sibs[i + 1] if i < len(sibs) - 1 else None
    if not (prev_ or next_):
        return ""
    parts = ['<nav class="pager" aria-label="Sąsiednie pozycje">']
    if prev_:
        parts.append(f'  <a class="pager__prev" href="{prefix}{prev_.path}/">'
                     f'<span>Poprzednia</span>{title_html(prev_.title)}</a>')
    if next_:
        parts.append(f'  <a class="pager__next" href="{prefix}{next_.path}/">'
                     f'<span>Następna</span>{title_html(next_.title)}</a>')
    parts.append("</nav>")
    return "\n".join(parts)


# -------------------------------------------------------------------- strony

SEARCH_ICON = ('<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" '
               'stroke-width="1.75" stroke-linecap="round" aria-hidden="true">'
               '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg>')


def search_form(index_url: str, scope: str = "", base: str = "", hint: str = "Szukaj, np. Praktica albo Ilford",
                label: str = "Szukaj na stronie") -> str:
    """Pole wyszukiwania. Bez skryptu zostaje ukryte; site.js je odsłania i obsługuje.

    scope – ścieżka działu (np. "analogowe/"): szuka tylko w tym dziale i jego podstronach.
    base – prefiks adresów względem strony głównej (na podstronach "../").
    """
    extra = f' data-scope="{escape(scope, quote=True)}" data-base="{base}"' if scope else ""
    return f"""<form class="search{' search--scoped' if scope else ''}" role="search" data-search="{base}{index_url}"{extra} hidden>
      <label class="search__field">
        {SEARCH_ICON}
        <input type="search" name="q" aria-label="{escape(label, quote=True)}" placeholder="{escape(hint, quote=True)}" autocomplete="off" autocapitalize="none" spellcheck="false" enterkeyhint="search">
      </label>
      <p class="search__status" role="status"></p>
      <ol class="search__results"></ol>
    </form>"""


def shelf_filter(cfg, photos: bool = False, refs: bool = False) -> str:
    """Pole zawężające listę galerii (albo zdjęcia galerii, po podpisach, albo wpisy
    <article class="ref"> strony tekstowej) na tej samej stronie. Bez skryptu zostaje ukryte."""
    default = ("Szukaj na zdjęciach, np. Leica albo Kodak" if photos else
               "Szukaj, np. Nikon, FG albo 1982" if refs else "Szukaj, np. Canon, AE-1 albo 1977")
    hint = cfg if isinstance(cfg, str) else default
    attr = " data-photo-filter" if photos else (" data-ref-filter" if refs else "")
    return f"""<form class="search search--shelf" role="search" data-shelf-filter{attr} hidden>
      <label class="search__field">
        {SEARCH_ICON}
        <input type="search" aria-label="Szukaj na tej liście" placeholder="{escape(hint, quote=True)}" autocomplete="off" autocapitalize="none" spellcheck="false" enterkeyhint="search">
      </label>
      <p class="search__status" role="status"></p>
    </form>"""


def find_node(sections: list[Node], path: str) -> "Node | None":
    for n in walk(sections):
        if n.path == path:
            return n
    return None


def home_photo(site: dict, sections: list[Node]) -> str:
    """Duże zdjęcie na stronie głównej, losowane przy każdym wejściu.
    Pula: zdjęcia z home.photos (ścieżka galerii/plik) oraz wszystkie poziome zdjęcia
    z działów wymienionych w home.pool (bez galerii na hasło, skanów i okładek).
    Bez skryptu widać pierwsze zdjęcie z puli."""
    home = site.get("home", {})
    galleries, photos, seen = [], [], set()

    def add(node: Node, p: dict) -> None:
        key = (node.path, p["file"])
        if key in seen:
            return
        seen.add(key)
        if not galleries or galleries[-1][0] != f"{node.path}/":
            galleries.append([f"{node.path}/", node.title])
        photos.append([len(galleries) - 1, p["file"], p.get("mini", p["file"]), p["w"], p["h"],
                       p.get("caption", "").strip()])

    for ref in home.get("photos", []):
        gpath, fname = ref.rsplit("/", 1)
        node = find_node(sections, gpath)
        p = next((x for x in node.photos if x["file"] == fname), None) if node else None
        if p:
            add(node, p)
    for root in home.get("pool", []):
        top = find_node(sections, root)
        for node in walk([top] if top else []):
            if node.locked or node.data.get("cover_only") or node.data.get("unit"):
                continue
            for p in node.photos:
                # "aparat": true w manifeście – zdjęcie samego aparatu na końcu galerii, nie do losowania.
                if p.get("aparat"):
                    continue
                if p["w"] / p["h"] >= home.get("min_ratio", 1.3):
                    add(node, p)
    if not photos:
        return ""
    gi, file, mini, w, h, cap = photos[0]
    href, title = galleries[gi]
    base = f"zdjecia/{href}"
    # Zwięzły zapis: g = [adres galerii, tytuł], p = [nr galerii, plik, miniatura, szer., wys., podpis].
    data = escape(json.dumps({"g": galleries, "p": photos}, ensure_ascii=False, separators=(",", ":")), quote=True)
    return f"""  <figure class="feature" aria-label="Zdjęcie z galerii" data-feature="{data}">
    <a class="feature__link" href="{href}">
      <picture><source srcset="{base}{file}" type="image/avif"><img src="{base}mini/{mini}" width="{w}" height="{h}" alt="{escape(cap or title, quote=True)}" decoding="async"></picture>
    </a>
    <figcaption class="feature__cap"><span class="feature__what">{escape(cap + ' – z galerii') if cap else 'Z galerii'}</span> <a href="{href}">{escape(title)}</a></figcaption>
  </figure>
"""


def recent_nodes(sections: list[Node], limit: int) -> list[Node]:
    """Galerie w kolejności dodania (data pierwszego commita z ich manifestem zdjęć)."""
    return [n for n, _ in recent_dated(sections, limit)]


def recent_dated(sections: list[Node], limit: int) -> list[tuple[Node, int]]:
    """Jak recent_nodes, ale z datą dodania (sekundy od 1970) – do kanału RSS."""
    try:
        out = subprocess.run(
            ["git", "log", "--diff-filter=A", "--name-only", "--format=@%ct", "--", "docs/zdjecia"],
            cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    seen, order, ts = set(), [], 0
    # Galerie jeszcze niezacommitowane (budowanie tuż przed commitem) – jako najnowsze.
    try:
        st = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all", "--", "docs/zdjecia"],
                            cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        st = ""
    now = int(time.time())
    for line in st.splitlines():
        code, f = line[:2], line[3:].strip()
        if ("?" in code or "A" in code) and f.startswith("docs/zdjecia/") and f.endswith("/index.json"):
            path = f[len("docs/zdjecia/"):-len("/index.json")]
            if path not in seen:
                seen.add(path)
                order.append((path, now))
    for line in out.splitlines():
        if line.startswith("@"):
            ts = int(line[1:])
        elif line.startswith("docs/zdjecia/") and line.endswith("/index.json"):
            path = line[len("docs/zdjecia/"):-len("/index.json")]
            if path not in seen:
                seen.add(path)
                order.append((path, ts))
    result = []
    for path, when in order:
        n = find_node(sections, path)
        if n and n.photos and not n.children and not n.data.get("cover_only"):
            result.append((n, when))
        if len(result) >= limit:
            break
    return result


def home_recent(site: dict, sections: list[Node]) -> str:
    nodes = recent_nodes(sections, site.get("home", {}).get("recent", 0))
    if not nodes:
        return ""
    frames = "\n".join(frame(n, "", heading="h3") for n in nodes)
    return f"""  <section class="home-block" aria-labelledby="nowe">
    <h2 class="home-block__title" id="nowe">Ostatnio dodane</h2>
    <div class="index index--recent">
{frames}
    </div>
  </section>
"""


def home_blog(site: dict, sections: list[Node]) -> str:
    path = site.get("home", {}).get("blog")
    node = find_node(sections, path) if path else None
    if not node or not node.body:
        return ""
    m = re.search(r'<article class="post">(.*?)</article>', node.body, re.S)
    if not m:
        return ""
    post = m.group(1)
    title = re.search(r"<h2>(.*?)</h2>", post, re.S)
    date = re.search(r'<p class="ref__meta">(.*?)</p>', post, re.S)
    paras = [x for x in re.findall(r"<p>(.*?)</p>", post, re.S)][:1]
    if not title:
        return ""
    lead = "".join(f"<p>{x}</p>" for x in paras)
    return f"""  <section class="home-block" aria-labelledby="blog">
    <h2 class="home-block__title" id="blog">Z bloga</h2>
    <article class="teaser">
      <h3 class="teaser__title"><a href="{path}/">{title.group(1)}</a></h3>
      {f'<p class="teaser__date">{date.group(1)}</p>' if date else ''}
      {lead}
      <p><a class="teaser__more" href="{path}/">Czytaj dalej</a></p>
    </article>
  </section>
"""


def render_home(site: dict, sections: list[Node], index_url: str) -> str:
    frames = "\n".join(frame(s, "") for s in sections)
    photo = home_photo(site, sections)
    extra = home_recent(site, sections) + home_blog(site, sections)
    sections_title = '  <h2 class="home-block__title home-block__title--index" id="dzialy">Działy</h2>\n' if (extra or photo) else ""
    return (
        head(site, f"{site['title']} – fotografia", site["description"], "", "", cover_image(None, sections))
        + header(site, sections, "", None, home=True)
        + f"""<main id="tresc">
  <section class="hero{' hero--with-photo' if photo else ''}">
    <div class="hero__text">
    <div class="hero__head">
      <div class="hero__badge"><img class="hero__logo" src="assets/fotohobby-logo.webp" width="934" height="663" alt="FotoHobby"></div>
      <h1 class="hero__name">{escape(site['title'])}</h1>
    </div>
    <p class="hero__intro">{escape(site['intro'])}</p>
    {search_form(index_url)}
    </div>
{photo}  </section>
{extra}{sections_title}  <section class="index" aria-label="Działy">
{frames}
  </section>
</main>
"""
        + footer(site, "")
    )


# ------------------------------------------------------------------ oś czasu

def year_of(text: str) -> tuple[int, str] | None:
    """Rok z podtytułu ("lead") aparatu albo z tytułu prospektu: pierwszy rok w tekście
    (1966–1971 → 1966), a gdy go nie ma – dekada słownie ("lata 50.", "koniec lat 60.")."""
    m = re.search(r"(1[89]\d\d|20\d\d)", text)
    if m:
        return int(m.group(1)), m.group(1)
    m = re.search(r"(koniec|początek|połowa)?\s*lat[a]?\s*(\d)0\.", text)
    if m:
        dec = 1900 + int(m.group(2)) * 10
        word = m.group(1)
        year = dec + {"koniec": 8, "początek": 2, "połowa": 5}.get(word, 5)
        return year, (f"{word} lat {m.group(2)}0." if word else f"lata {m.group(2)}0.")
    return None


def timeline_node(sections: list[Node]) -> "Node | None":
    return next((n for n in walk(sections) if n.kind == "timeline"), None)


def timeline_cameras(sections: list[Node], tl: Node) -> list[tuple[int, str, Node]]:
    """Aparaty na osi czasu: strony bez podstron w działach z "timeline.cameras", z rokiem w podtytule."""
    out = []
    for root in tl.data["timeline"].get("cameras", []):
        base = find_node(sections, root)
        for n in (walk(base.children) if base else []):
            if n.children:
                continue
            found = year_of(n.lead)
            if found:
                out.append((found[0], found[1], n))
    return sorted(out, key=lambda c: (c[0], c[2].title))


def timeline_ads(sections: list[Node], tl: Node) -> list[tuple[int, Node]]:
    """Reklamy i prospekty z rokiem w tytule (np. „Praktica L, 1971 r., polski”)."""
    out = []
    for root in tl.data["timeline"].get("ads", []):
        base = find_node(sections, root)
        for n in (walk(base.children) if base else []):
            if n.children or not n.has_content():
                continue
            m = re.search(r"(1[89]\d\d|20\d\d)", n.title)
            if m:
                out.append((int(m.group(1)), n))
    return sorted(out, key=lambda a: (a[0], a[1].title))


def timeline_link(sections: list[Node], node: Node, prefix: str) -> str:
    """Pod podtytułem aparatu: odnośnik do jego dekady na osi czasu."""
    tl = timeline_node(sections)
    if not tl or node.children or not node.lead:
        return ""
    roots = tl.data["timeline"].get("cameras", [])
    if not any(node.path.startswith(r + "/") for r in roots):
        return ""
    found = year_of(node.lead)
    if not found:
        return ""
    dec = found[0] // 10 * 10
    return (f'<p class="page__timeline"><a href="{prefix}{tl.path}/#d{dec}">'
            'Zobacz na osi czasu kolekcji</a></p>')


def timeline_block(sections: list[Node], tl: Node, prefix: str) -> str:
    """Oś czasu: dekady, w każdej aparaty według roku, pod nimi reklamy i prospekty z tych lat
    (pierwsze sześć widać, resztę rozwija „pokaż pozostałe” – działa bez skryptu)."""
    cams, ads = timeline_cameras(sections, tl), timeline_ads(sections, tl)

    def short(title: str) -> str:
        # Na osi rok stoi nad miniaturą, więc z tytułu prospektu znika rok i język.
        return re.sub(r",?\s*(ok\.\s*)?(1[89]\d\d|20\d\d)( r\.)?,?.*$", "", title).strip(" ,–-") or title

    def item(label: str, n: Node, ad: bool = False) -> str:
        f = frame(n, prefix, heading="h4" if ad else "h3")
        if ad:
            f = re.sub(r'(<h4 class="frame__title">).*?(</h4>)',
                       lambda m: m.group(1) + title_html(short(n.title)) + m.group(2), f, flags=re.S)
        return f.replace('<a class="frame', f'<a data-year="{escape(label, quote=True)}" class="tl__item frame', 1)

    decades = sorted({y // 10 * 10 for y, _, _ in cams} | {y // 10 * 10 for y, _ in ads})
    out = ['<nav class="tl__jump" aria-label="Dekady">'
           + "".join(f'<a href="#d{d}">{d}</a>' for d in decades) + "</nav>",
           '<div class="tl">']
    for d in decades:
        cs = [c for c in cams if c[0] // 10 * 10 == d]
        ad = [a for a in ads if a[0] // 10 * 10 == d]
        out.append(f'<section class="tl__decade" id="d{d}" aria-label="Lata {d}">\n<h2 class="tl__label">{d}</h2>')
        if cs:
            out.append('<div class="tl__row">\n' + "\n".join(item(lbl, n) for _, lbl, n in cs) + "\n</div>")
        if ad:
            first, rest = ad[:6], ad[6:]
            out.append(f'<h3 class="tl__sub">Reklamy i prospekty z tych lat ({len(ad)})</h3>')
            out.append('<div class="tl__row tl__row--ads">\n'
                       + "\n".join(item(str(y), n, True) for y, n in first) + "\n</div>")
            if rest:
                out.append(f'<details class="tl__more"><summary>pokaż pozostałe ({len(rest)})</summary>\n'
                           '<div class="tl__row tl__row--ads">\n'
                           + "\n".join(item(str(y), n, True) for y, n in rest) + "\n</div>\n</details>")
        out.append("</section>")
    out.append("</div>")
    return "\n".join(out)


def related_block(sections: list[Node], node: Node, prefix: str) -> str:
    """Karta aparatu: "related" w site.json – grupy odnośników do innych galerii
    (zdjęcia wykonane aparatem, prospekty, książki), pokazane jako małe kadry."""
    groups = []
    for g in node.data["related"]:
        found = [find_node(sections, p) for p in g.get("items", [])]
        missing = [p for p, n in zip(g.get("items", []), found) if n is None]
        if missing:
            raise SystemExit(f"{node.path}: w polu related nie ma takich stron: {', '.join(missing)}")
        frames = "\n".join(frame(n, prefix, heading="h4") for n in found)
        groups.append(f'<h3 class="related__title">{escape(g["title"])}</h3>\n'
                      f'<div class="shelf shelf--related">\n{frames}\n</div>')
    heading = escape(node.data.get("related_title", "Ten aparat na stronie"))
    return (f'<section class="related" aria-label="{heading}">\n'
            f'<h2 class="related__head">{heading}</h2>\n' + "\n".join(groups) + "\n</section>")


def render_node(site: dict, sections: list[Node], node: Node, index_url: str = "") -> str:
    prefix = "../" * node.depth
    parts = [breadcrumb(node, prefix)]
    parts.append(f'<h1 class="page__title">{title_html(node.title)}</h1>')
    if node.lead:
        parts.append(f'<p class="page__lead">{escape(node.lead)}</p>')
        parts.append(timeline_link(sections, node, prefix))
    if node.plate:
        rows = "".join(f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>" for k, v in node.plate)
        parts.append(f'<dl class="plate">{rows}</dl>')

    body, photos = node.body, node.photos
    if body:
        # "filter" na stronie tekstowej z wpisami <article class="ref"> (np. Reklamy filmowe):
        # pole zawężające wpisy po ich treści.
        if node.data.get("filter") and not node.children and 'class="ref"' in body:
            parts.append(shelf_filter(node.data["filter"], refs=True))
        parts.append(f'<div class="prose">\n{body}\n</div>')
    if node.children:
        frames = "\n".join(frame(c, prefix) for c in node.children)
        # "filter": true – nad listą pole zawężające ją po tytule (marka, model, rok, język).
        # W pozostałych działach: wyszukiwarka ograniczona do tego działu i jego podstron.
        if node.data.get("filter"):
            parts.append(shelf_filter(node.data["filter"]))
        elif index_url:
            parts.append(search_form(index_url, scope=f"{node.path}/", base=prefix,
                                     hint=f"Szukaj w dziale „{node.title}”",
                                     label=f"Szukaj w dziale {node.title}"))
        parts.append(f'<section class="shelf" aria-label="Zawartość działu">\n{frames}\n</section>')
    if photos:
        # "filter" w galerii: pole zawężające zdjęcia po podpisach (caption).
        if node.data.get("filter") and not node.children:
            parts.append(shelf_filter(node.data["filter"], photos=True))
        parts.append(photo_grid(node, prefix))
    if node.kind == "timeline":
        parts.append(timeline_block(sections, node, prefix))
    if node.data.get("related"):
        parts.append(related_block(sections, node, prefix))
    if node.locked:
        mode = "section" if node.is_section else ("child" if node.data.get("vault_child") else "gallery")
        parts.append(vault_form(node, prefix, mode))
    if not (body or node.children or photos or node.locked or node.kind == "timeline"):
        default = ("Zdjęcia do tej galerii są w przygotowaniu."
                   if node.kind == "gallery" else "Ta strona jest w przygotowaniu.")
        parts.append(empty_state(node.data.get("empty", default)))
    if not node.data.get("vault_child"):
        parts.append(siblings_nav(node, prefix))

    title = f"{node.title} – {site['title']}"
    description = node.lead or f"{node.title}{'' if node.title.endswith('.') else '.'} {site['description']}"
    return (
        head(site, title, description, prefix,
             None if node.data.get("vault_child") else f"{node.path}/",
             None if node.data.get("vault_child") else cover_image(node))
        + header(site, sections, prefix, node, home=False)
        + '<main id="tresc" class="page">\n'
        + "\n".join(p for p in parts if p)
        + "\n</main>\n"
        + footer(site, prefix)
    )


def render_404(site: dict, sections: list[Node]) -> str:
    # Strona błędu może się wyświetlić pod dowolnym adresem, więc używa ścieżek bezwzględnych.
    prefix = site["root_path"]
    return (
        head(site, f"Nie ma takiej strony – {site['title']}", site["description"], prefix)
        + header(site, sections, prefix, None, home=False)
        + f"""<main id="tresc" class="page">
<h1 class="page__title">Nie ma takiej strony</h1>
<p class="page__lead">Adres mógł się zmienić po przebudowie serwisu. Wybierz dział z menu albo wróć na <a href="{prefix}">stronę główną</a>.</p>
</main>
"""
        + footer(site, prefix)
    )


def render_contact(site: dict, sections: list[Node]) -> str:
    """Strona /kontakt/ (poza menu, odnośnik w stopce). Dane w site.json → "contact".
    Adres e-mail składa skrypt (data-mail), żeby nie leżał w HTML gotowy dla zbieraczy adresów."""
    c, prefix = site["contact"], "../"
    rows = []
    if c.get("email"):
        user, domain = c["email"].split("@", 1)
        rows.append(
            f'<p><span class="contact__label">E-mail</span> '
            f'<a data-mail="{escape(user, quote=True)}" data-domain="{escape(domain, quote=True)}">'
            f'{escape(user)} (małpa) {escape(domain)}</a></p>')
    if c.get("facebook"):
        rows.append(
            f'<p><span class="contact__label">Facebook</span> '
            f'<a href="{escape(c["facebook"], quote=True)}" rel="noopener noreferrer">profil FotoHobby</a></p>')
    if c.get("note"):
        rows.append(f'<h2>Prawa autorskie</h2>\n<p>{escape(c["note"])}</p>')
    return (
        head(site, f"Kontakt – {site['title']}", f"Kontakt. {site['description']}", prefix, "kontakt/")
        + header(site, sections, prefix, None, home=False)
        + '<main id="tresc" class="page">\n<h1 class="page__title">Kontakt</h1>\n'
        + '<div class="prose contact">\n' + "\n".join(rows) + "\n</div>\n</main>\n"
        + footer(site, prefix)
    )


# --------------------------------------------------------------------- start

def walk(nodes: list[Node]):
    for n in nodes:
        yield n
        yield from walk(n.children)


def plain(html_text: str) -> str:
    """Sam tekst z fragmentu HTML, w jednej linii."""
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html_text)).split())


def search_index(sections: list[Node]) -> list[dict]:
    """Spis dla wyszukiwarki: jedna pozycja na stronę.

    u = adres względem strony głównej, t = tytuł, p = działy nadrzędne,
    x = pozostałe teksty tej strony: opis, metryczka (aparat, obiektyw, film),
    słowa kluczowe (pole "keywords" w site.json), podpisy zdjęć i treść wpisu.
    Trafia tu wyłącznie to, co i tak jest jawne. Podpisy zdjęć z galerii na hasło
    są zaszyfrowane razem z listą zdjęć, więc w spisie ich nie ma.
    """
    entries = []
    for node in walk(sections):
        trail, n = [], node.parent
        while n:
            trail.append(n.title)
            n = n.parent
        extra = []
        if node.lead:
            extra.append(node.lead)
        extra += [f"{k}: {v}" for k, v in node.plate]
        keywords = node.data.get("keywords", [])
        if keywords:
            extra.append(", ".join(keywords))
        for p in node.photos:
            caption = p.get("caption", "").strip()
            if caption and caption not in extra:
                extra.append(caption)
        body = plain(node.body)
        if body:
            extra.append(body)
        entries.append({"u": f"{node.path}/", "t": node.title, "p": " › ".join(reversed(trail)), "x": extra})
    return entries


def write_discovery(site: dict, sections: list[Node]) -> None:
    """Mapa strony dla wyszukiwarek (sitemap.xml), robots.txt i kanał RSS z nowymi galeriami (nowosci.xml)."""
    if not site.get("site_url") or site.get("noindex"):
        return
    urls = [""] + (["kontakt/"] if site.get("contact") else [])
    urls += [f"{n.path}/" for n in walk(sections) if n.has_content() and not n.locked]
    sm = "\n".join(f"  <url><loc>{escape(site_url(u))}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + sm + "\n</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site_url('sitemap.xml')}\n", encoding="utf-8")

    from email.utils import formatdate
    items = []
    for n, when in recent_dated(sections, site.get("rss", 30)):
        link = escape(site_url(f"{n.path}/"))
        crumbs = " / ".join(a.title for a in reversed(list(ancestors(n))))
        desc = n.lead or (f"Nowa galeria w dziale {crumbs}" if crumbs else "Nowa galeria")
        img = cover_image(n)
        pic = f'<p><img src="{img[0]}" width="{img[1]}" height="{img[2]}" alt=""></p>' if img else ""
        items.append(f"""  <item>
    <title>{escape(n.title)}</title>
    <link>{link}</link>
    <guid isPermaLink="true">{link}</guid>
    <pubDate>{formatdate(when, usegmt=True)}</pubDate>
    <description>{escape(pic + "<p>" + escape(desc) + " – " + escape(n.count_label()) + "</p>")}</description>
  </item>""")
    (OUT / "nowosci.xml").write_text(f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>{escape(site['title'])} – nowe galerie</title>
  <link>{escape(site_url())}</link>
  <atom:link href="{escape(site_url('nowosci.xml'))}" rel="self" type="application/rss+xml"/>
  <description>{escape(site['description'])}</description>
  <language>pl</language>
{chr(10).join(items)}
</channel>
</rss>
""", encoding="utf-8")


def ancestors(node: Node):
    p = node.parent
    while p:
        yield p
        p = p.parent


def main() -> None:
    site = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
    SITE.update(site)
    sections = [Node(s) for s in site["sections"]]
    tl = timeline_node(sections)
    if tl:
        tl.data["_meta"] = plural(len(timeline_cameras(sections, tl)), "aparat", "aparaty", "aparatów")

    # Usuń poprzednio wygenerowane strony, zostaw zasoby i zdjęcia.
    for item in OUT.iterdir():
        if item.name in KEEP:
            continue
        shutil.rmtree(item) if item.is_dir() else item.unlink()

    entries = search_index(sections)
    if site.get("contact"):
        entries.append({"u": "kontakt/", "t": "Kontakt", "p": "", "x": ["e-mail, Facebook, FotoHobby, napisz"]})
    index_json = json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
    (OUT / "szukaj.json").write_text(index_json + "\n", encoding="utf-8")
    index_url = "szukaj.json?v=" + hashlib.sha1(index_json.encode("utf-8")).hexdigest()[:8]

    pages = 0
    (OUT / "index.html").write_text(render_home(site, sections, index_url), encoding="utf-8")
    (OUT / "404.html").write_text(render_404(site, sections), encoding="utf-8")
    pages += 2
    if site.get("contact"):
        (OUT / "kontakt").mkdir(exist_ok=True)
        (OUT / "kontakt" / "index.html").write_text(render_contact(site, sections), encoding="utf-8")
        pages += 1
    for node in walk(sections):
        target = OUT / node.path
        target.mkdir(parents=True, exist_ok=True)
        (target / "index.html").write_text(render_node(site, sections, node, index_url), encoding="utf-8")
        pages += 1
        # Galerie w sejfie: strony bez tytułu (podstawia go skrypt po odszyfrowaniu).
        for slug in node.vault_children:
            child = Node({"slug": slug, "title": node.title, "vault_child": True}, node)
            (target / slug).mkdir(parents=True, exist_ok=True)
            (target / slug / "index.html").write_text(render_node(site, sections, child, index_url), encoding="utf-8")
            pages += 1

    write_discovery(site, sections)
    photos = sum(len(n.photos) for n in walk(sections))
    print(f"Gotowe: stron: {pages}, zdjęć w galeriach: {photos}.")


if __name__ == "__main__":
    main()
