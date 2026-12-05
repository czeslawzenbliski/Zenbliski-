# zenbliski.pl

Osobista strona fotograficzna Czesława (dawniej fotohobbypl.com na WebWave).
Statyczna, bez zewnętrznych zależności, publikowana przez GitHub Pages z katalogu `docs/` gałęzi `main`.

Właściciel nie jest programistą. Rozmawiaj po polsku, konkretnie, bez żargonu.
Zmiany na stronie wprowadzasz i publikujesz sam; jego rolą jest dostarczyć zdjęcia i teksty oraz obejrzeć efekt.

## Układ repozytorium

- `content/site.json` – cała struktura: działy, galerie, tytuły, opisy. Jedyne źródło prawdy o nawigacji.
- `content/teksty/<ścieżka z "--" zamiast "/">.html` – opcjonalna treść podstrony (fragment HTML), np. `kolekcja--mamiya-c330s.html`.
- `build.py` – generator. Czyta `content/` i manifesty zdjęć, zapisuje HTML do `docs/` oraz spis dla wyszukiwarki `docs/szukaj.json`. Tylko biblioteka standardowa.
- `tools/add_photos.py` – zmniejsza zdjęcia, robi miniatury, usuwa EXIF, dopisuje do manifestu galerii. Duże zdjęcie zapisuje jako AVIF, miniaturę jako WebP. Wymaga Pillow z obsługą AVIF.
- `tools/check_viewer.py` – test podglądu zdjęć (dotyk, mysz, klawiatura). Wymaga Playwrighta.
- `tools/vault.py` – szyfrowanie galerii na hasło; `tools/check_protected.py` – test takiej galerii od początku do końca.
- `tools/check_search.py` – test wyszukiwarki (komputer i telefon). Wymaga Playwrighta.
- `docs/` – to, co widzi świat. HTML jest generowany, nie edytuj go ręcznie.
  - `docs/assets/` – `style.css`, `site.js`, fonty (edytowane ręcznie).
  - `docs/zdjecia/<ścieżka>/` – zdjęcia galerii, miniatury w `mini/`, manifest `index.json` (tu wpisuje się podpisy: pole `caption`). Wyjątek: Materiały reklamowe – tu tylko manifesty, pliki zdjęć w repozytorium `Zenbliski-zdjecia` (patrz niżej).

## Typowe zadania

Dodanie zdjęć do galerii:

    python3 tools/add_photos.py archiwalne/gucin /ścieżka/do/oryginałów
    python3 build.py

Dział Materiały reklamowe ma trzy poddziały: `foldery-i-prospekty` (po 1945 roku, wszystkie firmy, tytuł galerii to marka i model), `reklama-do-1945` (foldery, cenniki i ogłoszenia do 1945 roku; epoka ma pierwszeństwo przed rodzajem materiału) i `gadzety-reklamowe` (przedmioty z logo). Nową galerię dopisz jako dziecko właściwego poddziału, np. `materialy-reklamowe/foldery-i-prospekty/praktica-lb2`. Galerie w `foldery-i-prospekty` są ułożone alfabetycznie według tytułu (czyli marki); nowy prospekt wstaw we właściwe miejsce. Do tytułu prospektu dopisuj na końcu język, jeśli da się go rozpoznać, a przed nim rok, jeśli jest w prospekcie, np. „Olympus IS-100, 1994 r., włoski”, „Nikkormat FT2, włoski”.

Dział Kolekcja ma dwa poddziały: `aparaty` (jedna galeria na model, np. `kolekcja/aparaty/nikon-f2a`; od 23.11.2026 ułożone alfabetycznie według marki, w marce według modelu w kolejności „katalogowej”, np. Nikon F, F2A, F3, F4, F-301, FA, FE, FE2, FE10, FG, FG-20, FM2 – nowy aparat wstaw od razu we właściwe miejsce; tytuł zaczyna się od marki, np. „Welta – Welti I”; nad listą pole `filter` zawężające po tytule) i `na-przestrzeni-lat` (zdjęcia witryny z kolekcją, jedna galeria na datę, tytuł np. „Styczeń 2026”, slug `2026-styczen`; nowe daty dopisuj na końcu, kolejność od najstarszej). Panoramy półek dodawaj z `--edge=3600`, bo są bardzo szerokie.

Dział Biblioteka (`biblioteka`, w menu zaraz po Kolekcji) to rekomendacje publikacji o aparatach i fotografii z półki właściciela. Trzy poddziały: `ksiazki` (Książki), `albumy` (Albumy), `katalogi-i-leksykony` (Katalogi i leksykony: publikacje *o* aparatach, np. katalogi kolekcjonerskie i leksykony; firmowe katalogi i prospekty producentów idą do Materiałów reklamowych). Jedna publikacja = jedna galeria, np. `biblioteka/ksiazki/<autor-tytul>`: zdjęcia okładki i kilku rozkładówek od właściciela, tytuł galerii to tytuł publikacji, metryczka `plate`: Autor, Wydawnictwo, Rok (ewentualnie ISBN, język), opis właściciela w `content/teksty/`. Opisu nie wymyślaj; dane do metryczki odczytaj z okładki/stopki lub zapytaj. Prawo cytatu (art. 29 pr. aut.) pozwala na okładkę i kilka stron w celu recenzji z podaniem autora i źródła; nie publikuj obszernych skanów treści ani wielu zdjęć z cudzych albumów.

Dział Artykuły – linki – blog (`artykuly-blog`; adres zostaje stary) ma trzy podstrony tekstowe: `artykuly` (odnośniki do cudzych artykułów z gazet i portali, z krótkim omówieniem napisanym przez właściciela; bez kopiowania cudzego tekstu i zdjęć) `linki` (tytuł „Linki do stron”: ciekawe strony internetowe zebrane przez właściciela, głównie dla siebie, żeby mieć je w jednym miejscu) i `blog` (własne wpisy i artykuły właściciela). Treść jest w `content/teksty/artykuly-blog--artykuly.html`, `artykuly-blog--linki.html` i `artykuly-blog--blog.html`. Wpisy w `linki` opisuj podobnie jak artykuły (`<article class="ref">`): nazwa strony z odnośnikiem, polskie tłumaczenie nazwy w nawiasie (gdy strona nie jest po polsku), w metryczce właściciel lub autor strony (jeśli da się go ustalić ze strony, np. z „O nas” lub stopki; nie zgaduj) i język, a pod spodem krótki opis, o czym jest strona (tu opis pisze Claude, na życzenie właściciela; rzeczowo, na podstawie strony). Nazw marek i modeli aparatów nie odmieniaj i nie spolszczaj (właściciel: „Praktica”, nie „Praktiki”/„Praktikę”; „Kolekcja Praktica Mike'a Otto”), także w tłumaczeniach w nawiasie i w opisach. Nowe linki dopisuj na górze listy. Przed dodaniem sprawdź, czy strony już nie ma na liście. W `artykuly` wpisy są ułożone od najnowszego (według daty publikacji artykułu, nie daty dodania); każdy ma tytuł w oryginale z odnośnikiem, pod nim w nawiasie polskie tłumaczenie tytułu (gdy artykuł nie jest po polsku), a w metryczce autora, nazwę portalu/gazety, datę po polsku i język oryginału. Właściciel przysyła zwykle sam link: tytuł, autora, portal i datę odczytaj ze strony artykułu (WebFetch). Gdy strona się nie otwiera albo czegoś na niej brakuje, poproś go o brakujące dane; niczego nie zgaduj. Autora szukaj też na końcu tekstu i na ostatniej stronie artykułów podzielonych na strony (np. Foto-Kurier: „Tekst i zdjęcia testowe …”); podpis pod tekstem ma pierwszeństwo przed metadanymi strony. Przed dodaniem sprawdź, czy ten artykuł już jest na liście (ten sam adres, także z drobnymi różnicami w zapisie, albo ten sam tytuł); jeśli jest, nie dodawaj go drugi raz, tylko powiedz o tym właścicielowi. W `blog` wpisy (`<article class="post">`: tytuł, data publikacji, tekst właściciela bez zmian poza literówkami i interpunkcją) stoją od najnowszego; dłuższy tekst pokazuje pierwsze akapity, resztę chowa pod „więcej”. Zdjęcia w tekście wpisu: plik w `docs/zdjecia/artykuly-blog/blog/wpisy/` (AVIF 2000 px q68 + WebP 900 px q80, robione ręcznie przez Pillow), w treści `<figure class="post-img">` z `<picture>` i odnośnikiem do dużego pliku (ścieżki `../../zdjecia/...`). Każdy wpis kończy się (poza „więcej”, przed `</article>`) wierszem `<p class="post-contact">Masz uwagi? <a href="../../kontakt/">Napisz do mnie</a>.</p>` (zamiast komentarzy; decyzja właściciela 8.11.2026 – komentarzy nie robimy, bo wymagałyby zewnętrznej usługi). Dział Cyfrowe stoi celowo na końcu menu.

Reklamy filmowe (`materialy-reklamowe/reklamy-filmowe`, od 16.11.2026, koncepcja zaakceptowana przez właściciela): strona tekstowa z odnośnikami do dawnych reklam aparatów na YouTube, treść w `content/teksty/materialy-reklamowe--reklamy-filmowe.html`, wpisy `<article class="ref">` alfabetycznie według marki. Tylko odnośniki: NIE osadzaj odtwarzacza YouTube ani miniatur z i.ytimg.com (strona nie łączy się z zewnętrznymi serwerami). Wpis: tytuł filmu w oryginale z odnośnikiem `https://www.youtube.com/watch?v=<id>` (bez parametru `si`), polskie tłumaczenie w nawiasie, metryczka: marka · lata · kraj · język: <język> · kanał <nazwa> · YouTube · <data publikacji> · dodano <data>, pod spodem opis właściciela albo podana przez niego lista aparatów w filmie („Reklamy aparatów w filmie: …”; modele także do `keywords` działu) – nie wymyślaj. Tytuł i kanał odczytaj przez `curl "https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=<id>&format=json"` (WebFetch YouTube nie otwiera; daty publikacji i opisu oEmbed nie podaje). Przed dodaniem sprawdź, czy filmu nie ma już na liście. Gdy aparat ma kartę „Ten aparat na stronie”, można dodać grupę „Reklamy”. Nad listą jest pole zawężające wpisy po treści (`filter` przy stronie tekstowej z `<article class="ref">`: `shelf_filter(..., refs=True)` w `build.py`, `data-ref-filter` w `site.js`, 16.11.2026).

Odnośniki aparat ↔ zdjęcia (na życzenie właściciela, 6.11.2026): w galerii aparatu w `kolekcja/aparaty/...` tekst „Zdjęcia wykonane tym aparatem: <odnośnik do galerii w Analogowe>”, a w tej galerii w Analogowe „Aparat, którym wykonano te zdjęcia: <odnośnik> w kolekcji” (pliki w `content/teksty/`, ścieżki względne). Przy kilku galeriach z jednego aparatu wypisz je wszystkie. Rób to sam, bez pytania, za każdym razem, gdy zauważysz, że aparat z Kolekcji ma galerię zdjęć w Analogowe albo odwrotnie (zgoda właściciela 7.11.2026); powiedz mu o tym w odpowiedzi.

Karta aparatu (próba na Nikon F4, 8.11.2026): pole `related` w `site.json` przy galerii aparatu w `kolekcja/aparaty/...` – lista grup `{"title": "Zdjęcia wykonane tym aparatem" | "Prospekty" | "Książki", "items": [ścieżki stron]}`. Pod zdjęciami aparatu `build.py` (`related_block`) rysuje sekcję „Ten aparat na stronie” z małymi kadrami (okładki, tytuły, liczniki). Przy aparacie z kartą nie ma już tekstu „Zdjęcia wykonane tym aparatem” w `content/teksty/` (byłoby podwójnie); po stronie Analogowe tekst „Aparat, którym wykonano te zdjęcia” zostaje. Właściciel zaakceptował (8.11.2026); karty mają: Nikon F4, FE2, F3, FE, Yashica Electro 35 GSN, Adox 300, Rolleiflex 3,5 F Planar. Grupy: „Zdjęcia wykonane tym aparatem”, „Prospekty”, „W Bibliotece”, „Na blogu”. Karty robimy tylko przy mocnych powiązaniach (decyzja właściciela); aparaty z samą galerią zdjęć zostają przy napisie z odnośnikiem.

Oś czasu (`kolekcja/os-czasu`, od 5.12.2026, zaakceptowana przez właściciela): wpis w `site.json` z `"kind": "timeline"` i polem `timeline` (`cameras`: działy z aparatami – `kolekcja/aparaty`, `cyfrowe/aparaty-cyfrowe`; `ads`: `materialy-reklamowe`). `build.py` (`timeline_block`, `year_of`) układa aparaty według pierwszego roku z podtytułu `lead` (albo „lata 50.”, „koniec lat 60.”), w dekadach; pod nimi reklamy i prospekty z rokiem w tytule (sześć widać, reszta pod „pokaż pozostałe”). Aparat bez roku w `lead` nie trafia na oś – przy nowym aparacie zawsze dawaj podtytuł z rokiem. Na stronie aparatu pod podtytułem odnośnik „Zobacz na osi czasu kolekcji” do jego dekady (`timeline_link`). Okładka: kolaż w `docs/zdjecia/kolekcja/os-czasu` (`cover_only`). Praktica 35 M nie ma jeszcze podtytułu (brak danych).

Notatki o aparatach w Kolekcji: nie opisuj obiektywu założonego na zdjęciach (właściciel do zdjęć zakłada zwykle ten sam obiektyw, przy Nikonach prawie zawsze ten sam; decyzja 3.12.2026). Wyjątek: obiektyw dedykowany albo kupiony w komplecie z aparatem (np. Tamron z pudełkiem przy Minolcie Dynax 4) oraz aparaty z obiektywem stałym.

Tytuł galerii w Analogowe: aparat, (obiektyw,) film, miejsce i rok, np. „Nikon F70, Nikkor 50 mm 1:1,4, Kodak Gold 200, Warszawa 2025 r.”. Sposobu wywołania i skanera nie wpisuj do tytułu (decyzja właściciela 7.11.2026), tylko do metryczki `plate`: „Wywołanie” (np. Rodinal) i „Skan” (np. Epson V850 Pro). Właściciel będzie te dane stopniowo uzupełniał w istniejących galeriach.

W galeriach działu Analogowe ostatnie zdjęcie może pokazywać aparat, którym je zrobiono (właściciel przysyła je z nazwą aparatu; dodaj na koniec galerii zrobionej tym aparatem, a gdy takich galerii jest kilka, zapytaj). W manifeście takie zdjęcie ma `"aparat": true`, dzięki czemu nie trafia do losowania na stronie głównej.

Długi tekst nad galerią można przyciąć do początku z rozwijaniem: w pliku z `content/teksty/` po pierwszym fragmencie wstaw `<details class="more"><summary><span class="more__open">więcej</span><span class="more__close">zwiń</span></summary>`, a na końcu `</details>` (przykład: Franaszek w `reklama-do-1945`). Działa bez skryptu.

Skany z drobnym tekstem (prospekty w dziale Materiały reklamowe) dodawaj z `--edge=2400`, żeby tekst był ostry po powiększeniu.
Do czytania służy w podglądzie przycisk „Powiększ” (na komputerze) albo powiększenie dwoma palcami (na telefonie).

Pełny ekran w podglądzie, kolejność wybrana przez właściciela: miniatura → zwykły podgląd → pełny ekran → zwykły podgląd. Na telefonie i tablecie pełny ekran włącza stuknięcie w zdjęcie (bez przycisków, przesuwanie palcem działa), ponowne stuknięcie wraca. Na komputerze przycisk z ikoną w prawym górnym rogu (albo klawisz F), powrót kliknięciem w zdjęcie lub Esc. Na pełnym ekranie przeglądarka nie powiększa strony sama, więc powiększanie robi skrypt: dwa palce albo kółko myszy (też klawisze + − 0), powiększone zdjęcie przesuwa się palcem lub myszą, a stuknięcie (kliknięcie) w nie najpierw wraca do całego zdjęcia, dopiero następne wychodzi z pełnego ekranu. Na pełny ekran przechodzi warstwa `.lb__frame` wewnątrz okna podglądu, nie cała strona (strona przykryłaby zdjęcie). iPhone nie pozwala stronom chować paska Safari, więc tam zdjęcie zajmuje całe okno przeglądarki.

Nowa galeria lub dział: dopisz wpis w `content/site.json`, potem `python3 build.py`.
Pola wpisu: `slug`, `title`, opcjonalnie `lead`, `kind` (`gallery` domyślnie albo `text`), `plate` (metryczka: aparat, obiektyw, film), `cover` (nazwa pliku okładki), `cover_pos` (przesunięcie kadru okładki, np. `50% 20%`), `cover_crop` (`{"file": "<nazwa>.webp", "w": 900, "h": 600}` – osobny, przycięty plik okładki w `mini/` galerii, spoza manifestu; gdy samo `cover_pos` nie wystarcza, bo aparat zajmuje mały fragment zdjęcia; robiony ręcznie Pillow z dużego AVIF, WebP q80, 900×600), `unit` (`strona` dla skanów prospektów, wtedy licznik pokazuje „8 stron”), `empty` (tekst pustej strony), `keywords` (lista słów, po których stronę ma znajdować wyszukiwarka, niewidoczna na stronie), `cover_only` (`true`: zdjęcia tego wpisu służą tylko za okładkę na liście działów, np. okładka działu tekstowego; dodaje się je zwykłym `add_photos.py`), `filter` (`true` albo własny tekst podpowiedzi: nad listą podstron pole zawężające ją po tytule – marka, model, rok, język; włączone w `foldery-i-prospekty`; w galerii ze zdjęciami to samo pole zawęża zdjęcia po podpisach `caption`, np. `reklamy-z-prasy-fotograficznej`), `meta` (podpis pod tytułem na liście zamiast wyliczonej liczby, `""` = bez podpisu), `children`.

Strona główna: na komputerze logo, opis i wyszukiwarka po lewej, obok duże zdjęcie (na telefonie małe logo w lewym górnym rogu obok przycisku Menu — ujemny margines `.hero--with-photo`, nagłówek `.top` leży nad nim; przy otwartym menu klasa `menu-open` cofa przesunięcie; zdjęcie pod wyszukiwarką) (losowane przy każdym wejściu z puli: `home.photos` w `site.json` – wpisy „ścieżka-galerii/plik.avif”, pierwsze widać bez skryptu – plus wszystkie poziome zdjęcia z działów w `home.pool`, obecnie `analogowe`; bez galerii na hasło i skanów; to samo zdjęcie nie wypada dwa razy z rzędu), potem „Ostatnio dodane” (`home.recent` = liczba galerii, kolejność wg daty dodania manifestu zdjęć w historii gita), potem „Działy”. Blok „Z bloga” jest gotowy, ale wyłączony na życzenie właściciela; włącza go `home.blog: "artykuly-blog/blog"`.

Nagłówek każdej podstrony: w lewym górnym rogu małe logo FotoHobby w kole (`docs/assets/fotohobby-kolo.webp`, 3,25 rem, na telefonie 2,75 rem), pod nim napis Zenbliski; dodaje je `header()` w `build.py`, więc nowe strony mają je same. Na stronie głównej go nie ma (tam jest duże logo).

Strona Kontakt (`/kontakt/`) jest poza menu, prowadzi do niej odnośnik w stopce. Dane w `content/site.json` → `contact` (`email`, `facebook`, `note` – notka „Prawa autorskie” o materiałach reklamowych, dodana na życzenie właściciela 6.11.2026); tworzy ją `render_contact` w `build.py`. Adres e-mail jest w HTML rozbity, klikalny odnośnik składa `site.js` (ochrona przed zbieraczami adresów). Formularza kontaktowego nie robimy: wymagałby zewnętrznej usługi.

Po każdej publikacji podaj właścicielowi pełny link do dodanej lub zmienionej podstrony (adres strony + ścieżka z `site.json` + `/`, np. `https://czeslawzenbliski.github.io/Zenbliski-/materialy-reklamowe/foldery-i-prospekty/canon-compact-1977/`; po przepięciu domeny `https://zenbliski.pl/...`).

Po każdej zmianie: uruchom `build.py`, obejrzyj wynik w przeglądarce (komputer i telefon), dopiero potem commit i push do `main`.

Po zmianach w `docs/assets/site.js` albo w stylach podglądu zdjęć (`.lb…`) uruchom też `python3 tools/check_viewer.py`.
Skrypt stuka w strzałki i przesuwa palcem tak jak człowiek na telefonie. Sam zrzut ekranu tego nie wykaże: pierwsza wersja podglądu wyglądała dobrze, a na telefonie nie działała.

## Widoczność w wyszukiwarkach i podglądy linków (od 26.11.2026)

`build.py` (`write_discovery`, `head`, `cover_image`) przy każdym budowaniu zapisuje `docs/sitemap.xml` (mapa strony; bez galerii na hasło i sejfu, bez pustych stron), `docs/robots.txt` i `docs/nowosci.xml` (kanał RSS: 30 ostatnio dodanych galerii, kolejność jak „Ostatnio dodane”). Każda strona ma `og:url`, `canonical`, `og:description` i `og:image` (miniatura okładki WebP, pełny adres; przy galeriach na hasło bez obrazka). Adres bazowy: `site.json` → `site_url`. Weryfikacja Google Search Console: `site.json` → `google_verification` (kod z metatagu, wstawiany do `<head>`).

## Wyszukiwarka

Pole z lupką na stronie głównej. Działa w całości w przeglądarce: `build.py` zapisuje spis `docs/szukaj.json`, a `site.js` (funkcja `initSearch`) go przeszukuje. Żadnej zewnętrznej usługi.

- Na każdej stronie działu z podstronami (Archiwalne, Analogowe, Kolekcja, Aparaty, Materiały reklamowe itd.) jest wyszukiwarka tylko dla tego działu: ten sam spis `szukaj.json`, zawężony w `initSearch` do adresów zaczynających się od ścieżki działu (`data-scope`, `data-base` w `search_form`). Wyjątek: działy z polem `filter` (Foldery i prospekty) mają zamiast niej filtr listy.
- Szuka tylko w tekście: tytuły, opisy (`lead`), metryczki (`plate`: aparat, obiektyw, film), słowa kluczowe (`keywords`), podpisy zdjęć (`caption` w manifeście galerii) i treść z `content/teksty/`. Tego, co widać wyłącznie na zdjęciu, nie znajdzie.
- Żeby galerię dało się znaleźć po czymś, czego nie ma w tytule (np. po nazwie filmu albo po markach widocznych na zdjęciach), dopisz to w `plate`, w podpisach albo w `keywords`. Słowa podaje właściciel; nie wymyślaj ich.
- Z galerii na hasło do spisu trafia tylko to, co jawne (tytuł, opis). Podpisy jej zdjęć są zaszyfrowane.
- Po zmianach w `initSearch`, w stylach `.search…` albo w `search_index` w `build.py` uruchom `python3 tools/check_search.py`.

## Galerie na hasło

Dla zdjęć, których nie mają oglądać postronni (u właściciela: rodzinne zdjęcia z ludźmi). Repozytorium i strona są publiczne, więc takie zdjęcia trafiają tu wyłącznie zaszyfrowane, a przeglądarka odszyfrowuje je po wpisaniu hasła. Szczegóły w `tools/vault.py`.

    HASLO_GALERII='...' python3 tools/add_photos.py --protect <ścieżka-galerii> /ścieżka/do/oryginałów
    python3 build.py

- Galerię trzeba najpierw dopisać w `content/site.json` jak każdą inną. `--protect` jest potrzebne tylko przy zakładaniu; przy kolejnych dodaniach wystarczy hasło.
- Hasło podaje właściciel w rozmowie. Nigdy nie zapisuj go w repozytorium, w komunikacie commita, w dokumentach projektu ani w pamięci. Bez hasła nie da się dodać zdjęć do istniejącej galerii, więc poproś o nie.
- Hasło musi być długie (kilka przypadkowych słów, minimum 12 znaków). Zaszyfrowane pliki są publiczne i każdy może zgadywać hasło u siebie bez ograniczeń; narzędzie odrzuca krótsze.
- Oryginały i odszyfrowane kopie trzymaj poza repozytorium (katalog roboczy sesji). Przed commitem sprawdź `git status`: w katalogu galerii mają być tylko `lock.json` i pliki `*.bin`.
- Galeria na hasło nie ma okładki ani licznika; na listach widać przy niej „na hasło”. Tytuł, opis i ewentualny tekst z `content/teksty/` pozostają jawne.
- Nie da się mieszać w jednej galerii zdjęć jawnych i zaszyfrowanych.
- Zmiana hasła nie zabezpieczy zdjęć dodanych wcześniej: stare zaszyfrowane pliki zostają w historii repozytorium i otwiera je stare hasło. Powiedz to właścicielowi, jeśli hasło wycieknie.
- Po zmianach w `tools/vault.py`, w trybie `--protect` albo w części „galeria na hasło” pliku `site.js` uruchom `python3 tools/check_protected.py` oraz `python3 tools/check_viewer.py`.

### Sejf: dział na hasło z galeriami w środku

„Gucin, zdjęcia rodzinne” (`archiwalne/gucin-zdjecia-rodzinne`) to sejf: hasło wpisuje się raz przy wejściu, galerie w środku otwierają się już bez pytania – klucz działu zostaje w `sessionStorage` karty do jej zamknięcia; samo hasło nigdzie. Wszystko dalej leży zaszyfrowane (`tools/vault.py`, część „sejf”).

- Tytuły galerii w sejfie są zaszyfrowane (bywają w nich nazwiska – nie wpisuj ich nigdzie jawnie: ani tu, ani w commitach), adresy neutralne (`galeria-1`, `galeria-2`…). Nie ma ich w `site.json` ani w wyszukiwarce; `build.py` robi dla nich strony bez tytułu (podstawia go `site.js`). W `site.json` jest tylko sam dział.
- Obsługa (hasło w `HASLO_GALERII`, jak wyżej):

      python3 tools/sejf.py lista archiwalne/gucin-zdjecia-rodzinne
      python3 tools/sejf.py nowa  archiwalne/gucin-zdjecia-rodzinne "Tytuł galerii"   # wypisuje np. galeria-3
      python3 tools/add_photos.py archiwalne/gucin-zdjecia-rodzinne/galeria-3 /ścieżka/do/zdjęć
      python3 tools/sejf.py tytul archiwalne/gucin-zdjecia-rodzinne galeria-3 "Nowy tytuł"

- Podpisy z nazw plików: właściciel przysyła ZIP (zdjęcia wklejone w rozmowę tracą nazwy). Nazwy z Maca bywają w NFD – porównuj po `unicodedata.normalize("NFC", …)`. Listę podpisów pokaż właścicielowi przed publikacją.
- Po zmianach w sejfie uruchom też ręczny test w przeglądarce: hasło na wejściu, przejście do galerii bez hasła, wejście bezpośrednio na adres galerii (pyta o hasło).

## Zdjęcia w osobnym repozytorium (od 6.11.2026)

Pliki zdjęć działu Materiały reklamowe (AVIF i miniatury WebP) leżą w osobnym repozytorium `czeslawzenbliski/Zenbliski-zdjecia` (lokalnie `../zenbliski-zdjecia`), publikowanym przez GitHub Pages pod https://zdjecia.zenbliski.pl/ (CNAME w OVH: zdjecia → czeslawzenbliski.github.io.). Powód: strona zbliżała się do limitu 1 GB, a publikacje GitHub Pages przekraczały czas. Ustawienie: `site.json` → `external_photos` (ścieżka działu, adres, katalog). W tym repozytorium zostają manifesty `docs/zdjecia/materialy-reklamowe/**/index.json` (czyta je `build.py`); `photo_base()` w `build.py` buduje adresy zdjęć, a `tools/add_photos.py` sam zapisuje pliki zdjęć do `../zenbliski-zdjecia/<ścieżka>/` i manifest tutaj. Przy dodawaniu prospektu: commit i push w OBU repozytoriach (najpierw zdjęcia, potem strona) i sprawdzenie, że zdjęcia otwierają się pod zdjecia.zenbliski.pl. Repo zdjęć trzeba sklonować na początku sesji (`git clone --depth 1 https://github.com/czeslawzenbliski/Zenbliski-zdjecia ../zenbliski-zdjecia`). Publikacje GitHub Pages bywają wolne lub przerywane („Timeout reached”); wtedy ponów pustym commitem.

## Zasady

- Format zdjęć: duże w AVIF (jakość 68), miniatury w WebP (jakość 80). Ustawienia dobrane pomiarem tak, żeby wierność nie była niższa niż JPEG 85/78, przy ok. 40% mniejszej wadze. Nie obniżaj jakości „na oko”; właścicielowi zależy na braku widocznej straty. Miniatury zostają w WebP, bo starsze urządzenia nie otwierają AVIF i pokazują wtedy w podglądzie miniaturę.
- Do repozytorium trafiają tylko zdjęcia po `add_photos.py`, nigdy oryginały ani skany w pełnej rozdzielczości. Limit GitHub Pages to 1 GB na całą stronę; skrypt wypisuje bieżące zużycie.
- Nie wymyślaj treści w imieniu właściciela: opisów zdjęć, dat, historii sprzętu. Jeśli czegoś brakuje, zostaw stan „w przygotowaniu” i zapytaj.
- Wszystkie linki wewnętrzne są względne, więc strona działa i pod adresem tymczasowym, i pod własną domeną. Wyjątkiem jest `404.html`, który korzysta z `root_path`.
- Wygląd: ciemne tło, mosiężne akcenty, nagłówki Playfair Display, tekst Jost. Fonty są hostowane lokalnie, strona nie używa ciasteczek i nie łączy się z zewnętrznymi serwerami. Jedyny wyjątek, zgoda właściciela 4.11.2026: licznik odwiedzin GoatCounter (`site.json` → `goatcounter`, skrypt `gc.zgo.at/count.js` dodawany w `footer()`; bez ciasteczek, statystyki tylko na koncie właściciela zenbliski.goatcounter.com). Innych zewnętrznych usług nie dokładaj.
- Narożniki ramki celownika (na pustych kadrach i po najechaniu na zdjęcie) to jedyny ozdobnik. Nie dokładaj kolejnych.

## Własna domena (uruchomiona 4.11.2026)

Strona działa pod https://zenbliski.pl/ (`root_path: "/"`, `noindex: false`, plik `docs/CNAME`). DNS w OVH: 4 wpisy A @ → 185.199.108–111.153, CNAME www → czeslawzenbliski.github.io., serwery DNS OVH. Stary fotohobbypl.com przekierowuje osobne repozytorium `czeslawzenbliski/fotohobbypl` (Pages, CNAME fotohobbypl.com, mapa starych adresów WebWave w index.html/404.html). Linki podawane właścicielowi: `https://zenbliski.pl/...`.
Kroki, które wykonano przy przepięciu:

1. W `content/site.json` ustaw `"root_path": "/"` i `"noindex": false`.
2. Dodaj plik `docs/CNAME` z treścią `zenbliski.pl`.
3. `python3 build.py`, commit, push.
4. Właściciel ustawia rekordy DNS u rejestratora i włącza „Enforce HTTPS” w ustawieniach Pages.
5. Rozważ strony przekierowujące ze starych adresów WebWave (`/o-nas`, `/galeria`, `/kontakt`, `/archiwum`, `/akcesoria-foto`, `/akcesoria-foto-2`, `/artykuly`, `/foto-ciekawostki`).
