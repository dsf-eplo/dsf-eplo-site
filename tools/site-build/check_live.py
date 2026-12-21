#!/usr/bin/env python3
"""Checks of the dsf-eplo.org live base (the files on the host, copied exactly): forbidden text, local links and
anchors, parity of the six language versions, duplicate ids, Research descriptions. Known differences that wait for a
decision of the Director are listed apart (KNOWN), so that a new problem stands out.
Usage: check_live.py <folder with the live files>
Since 26 November 2026 the live files are the base of the site (claude/Site_Live_Base_2026-11-26.md); this check
replaces check_static.py and es/check_static.py, which belonged to the retired generator build."""
import collections, pathlib, re, sys, urllib.parse
from bs4 import BeautifulSoup
import research_desc

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'out')
# files on the host that are not pages of the site: the Google site-verification file and a page that only redirects
SKIP = {'google327cead4dc0e2390.html', 'consultation_1.html'}
PAGES = sorted(p.relative_to(OUT).as_posix() for p in OUT.rglob('*.html') if p.name not in SKIP)
SOUP, RAW = {}, {}
for p in PAGES:
    RAW[p] = (OUT / p).read_text(encoding='utf-8')
    SOUP[p] = BeautifulSoup(RAW[p], 'html.parser')
problems = collections.defaultdict(list)


def visible(soup):
    s = BeautifulSoup(str(soup), 'html.parser')
    for t in s(['script', 'style', 'template']):
        t.decompose()
    return s


def attr_texts(soup):
    for el in soup.find_all(True):
        for k in ('title', 'aria-label', 'alt', 'placeholder', 'content', 'value', 'label'):
            v = el.get(k)
            if v and not v.startswith('data:'):
                yield k, v


# Comment Register (comment_register.py). What a respondent wrote is published as received and is not edited: a comment
# may name "Volume II" or use brackets. Those words are set aside for the wording rules, the brackets and the search for
# English left in a translation. (Written again on 6 October 2026 after two sessions saved this file at the same minute;
# the register session's own lines were lost. Same rule, as described in claude/Comment_Register_2026-10-06.md.)
WROTE = '#register .rg-name, #register .rg-org, #register .rg-about, #register .rg-text, #register .rg-facts dd'


def own_words(p):
    """The page without what respondents wrote: (soup, source). Pages without published comments come back as they are."""
    if not SOUP[p].select_one('#register .rg-item'):
        return SOUP[p], RAW[p]
    s = BeautifulSoup(RAW[p], 'html.parser')
    for el in s.select(WROTE):
        el.decompose()
    return s, str(s)


# ------------------------------------------------------------------ 1. forbidden text
FORBID = [
    # Director, 14 December 2026: the office is the Administrative Office in every language (EN Administrative Office,
    # UK Адміністративний офіс, FR Bureau administratif, EL Διοικητικό Γραφείο, DE Verwaltungsbüro, ES Oficina Administrativa).
    ('Project Office', r'(?i)project office|проєктн\w* офіс|проектн\w* офіс|bureau de projets|γραφεί\w* έργων|projektbür|oficina de proyectos'),
    ('ISO 9001 family', r'9001|14001|45001'),
    ('23 cases', r'\b23\s+(cases|кейс\w*|справ\w*|cas\b|affaires|περιπτώσ\w*|υποθέσ\w*|Fälle\w*)|23 cases|twenty-three'),
    ('first public-law standard', r'first public-law|first public law|перш\w+ публічно-правов\w+|premi[èe]re norme|πρώτο\w* πρότυπο|erste[rnsm]? öffentlich-rechtliche[rnsm]? Standard'),
    # Since 6 October 2026 the two volumes are shown under Publications (the three covers on the Research pages) and
    # named nowhere else: on those pages the rule is applied to the page without its three book figures.
    ('Volumes I and II', r'Volumes?\s+(I{1,2}|[12])\b|\bVols?\.\s*(I{1,2}|[12])\b|[Тт]ом\w*\s+(I{1,2}|[12])\b|Tomes?\s+(I{1,2}|[12])\b|Τόμ\w*\s+([IΙ]{1,2}|[12])\b|B[aä]nde?n?\s+(I{1,2}|[12])\b|two volumes|zwei Bände|Digital Public Law and Governance'),
    ('books as the source of the method', r'publications behind the method|на яких ґрунтується методологія|sur lesquelles repose la méthode|στις οποίες στηρίζεται η μέθοδος|beruht die Methode|descansa el método|se basa el método'),
    ('appointed Director', r'appointed Director'),      # "appointed as Director", 6 October 2026
    # team entries: the ISO courses are named as courses (team_iso.py), 7 October 2026; the new wording has "Auditor/Lead Auditor"
    ('Lead Auditor as a title', r'(?<!Auditor/)Lead Auditor|Провідний аудитор|(?<!/)auditeur principal|Επικεφαλής επιθεωρητής|Leitender Auditor|(?<!/)auditor jefe'),
    ('course detail', r'\bChapters?\s+\d|\bchapters\s+\d|\bNovaria\b|\bARGOS\b|marking rubric'),      # not published since 6 October 2026
    ('subscription closed', r'Subscription by email is not yet open|Subscription opens with the first issue|Підписку електронною поштою ще не відкрито|Підписка відкриється з виходом|L’abonnement par courriel n’est pas encore ouvert|Η εγγραφή μέσω ηλεκτρονικού ταχυδρομείου δεν έχει ανοίξει|Das Abonnement per E-Mail ist noch nicht|La suscripción por correo electrónico aún no'),      # a Subscribe button stands there since 6 October 2026
    ('prof.cyberlaw', r'prof\.cyberlaw|cyberlaw@'),
    ('gmail', r'gmail\.com'),
    ('placeholder words', r'\bTBC\b|\bTBD\b|lorem ipsum|\[confirm|\bXXX\b'),
    ('template marks', r'\{\{|\}\}|%s|%\(|\bundefined\b|\bNaN\b'),
    # Director, 24 November 2026: no mention of Cyber Diia anywhere on the site
    ('Cyber Diia', r'Cyber\s*Di[iy]a|Kiber\s*Di[iy]a|Кібер\s*-?\s*Ді[яїюєй]|Кибер\s*Ди[яию]|Σάιμπερ\s*Ντία|Κίμπερ\s*Ντία'),
    # names removed from the team page: Serhii Veretiuk (25 November 2026)
    ('removed team member', r'Veretiuk|Veretyuk|Верет[юу]к|Βερετιούκ|Wereti?uk'),
    # Director, 24 November 2026: the Director's own bio does not carry these lines
    ('Director bio line', r'General Editor of|Генеральний редактор видання'),
]
RESEARCH = re.compile(r'^research(-[a-z]{2})?\.html$')
for p in PAGES:
    own, own_raw = own_words(p)
    vis = visible(own)
    text = vis.get_text(' ')
    attrs = ' \n '.join(v for _, v in attr_texts(vis))
    # raw source without embedded data (base64 can contain any digits)
    raw = re.sub(r'data:[a-z0-9/+.-]+;base64,[A-Za-z0-9+/=]+', 'data:', own_raw)
    if re.search(r'\bTEST-\d{4}\b|Invented test entry', RAW[p]):
        problems[p].append('COMMENT REGISTER holds the invented test entries of test_comment_register.py: this page is never uploaded')
    books = SOUP[p].select('figure.book')
    if RESEARCH.match(p):
        if len(books) != 3 or not all(f.img and f.img.get('alt') and not f.get_text(strip=True) for f in books):
            problems[p].append('PUBLICATIONS: expected three covers without captions (Volume I, Volume II, textbook), found %d' % len(books))
        # Director's instruction of 26 November 2026: a Research page whose description reads only "Publications" gives
        # a link preview that LinkedIn flags as too short. research_desc.py holds the texts and the minimum (MIN_DESC).
        for key, val in (('name', 'description'), ('property', 'og:description')):
            el = SOUP[p].find('meta', attrs={key: val})
            n = len(el.get('content', '')) if el else 0
            if n < research_desc.MIN_DESC:
                problems[p].append('DESCRIPTION %s of a Research page has %d characters, at least %d required (research_desc.py)'
                                   % (val, n, research_desc.MIN_DESC))
        nb = BeautifulSoup(RAW[p], 'html.parser')
        for f in nb.select('figure.book'):
            f.decompose()
        nbv = visible(nb)
        NOBOOK = (nbv.get_text(' '), ' \n '.join(v for _, v in attr_texts(nbv)),
                  re.sub(r'data:[a-z0-9/+.-]+;base64,[A-Za-z0-9+/=]+', 'data:', str(nb)))
    elif books:
        problems[p].append('book figures outside the Research page: %d' % len(books))
    for name, rx in FORBID:
        hays = (('text', text), ('attributes', attrs), ('source', raw))
        if name == 'Volumes I and II' and RESEARCH.match(p):
            hays = (('text', NOBOOK[0]), ('attributes', NOBOOK[1]), ('source', NOBOOK[2]))
        for where, hay in hays:
            if name == 'template marks' and where == 'source':
                continue
            for m in re.finditer(rx, hay, re.I if name != 'template marks' else 0):
                ctx = hay[max(0, m.start() - 50):m.end() + 50].replace('\n', ' ')
                problems[p].append('FORBIDDEN %s in %s: …%s…' % (name, where, ctx))
                break
    for where, hay in (('text', text), ('attributes', attrs)):
        hay = re.sub(r'\[(19|20)\d\d\]', '', hay)   # neutral citations of judgments, e.g. [2021] FCA 634
        for m in re.finditer(r'[\[\]]', hay):
            ctx = hay[max(0, m.start() - 60):m.end() + 60].replace('\n', ' ')
            problems[p].append('BRACKET in %s: …%s…' % (where, ctx))

# ------------------------------------------------------------------ 2. links and anchors
IDS = {p: {el['id'] for el in SOUP[p].find_all(id=True)} | {el['name'] for el in SOUP[p].find_all('a', attrs={'name': True})}
       for p in PAGES}
n_links = 0
external = collections.Counter()
for p in PAGES:
    base = pathlib.PurePosixPath(p).parent
    for el in SOUP[p].find_all(True):
        for k in ('href', 'src', 'poster', 'data-href'):
            v = el.get(k)
            if v is None:
                continue
            if v.startswith(('mailto:', 'tel:', 'data:', 'javascript:')):
                if v.startswith('mailto:') and not re.match(r'mailto:(info@dsf-eplo\.org|[a-z.]+@eplo\.int)', v):
                    problems[p].append('MAILTO other than the Institute address: %s' % v[:80])
                continue
            if re.match(r'^[a-z]+://', v) or v.startswith('//'):
                external[urllib.parse.urlsplit(v).netloc] += 1
                continue
            n_links += 1
            u = urllib.parse.urlsplit(v)
            path = urllib.parse.unquote(u.path)
            if path in ('./', '.'):
                path = 'index.html'      # the host serves index.html for the site root
            target = p if not path else (base / path).as_posix()
            target = pathlib.PurePosixPath(target)
            parts = []
            for seg in target.parts:
                if seg == '..':
                    if not parts:
                        problems[p].append('LINK leaves the site: %s' % v)
                    else:
                        parts.pop()
                elif seg != '.':
                    parts.append(seg)
            target = '/'.join(parts)
            f = OUT / target
            if not f.is_file():
                problems[p].append('BROKEN %s="%s" (no file %s)' % (k, v, target))
                continue
            if u.fragment and target.endswith('.html'):
                if urllib.parse.unquote(u.fragment) not in IDS[target]:
                    problems[p].append('BROKEN ANCHOR %s="%s" (no id "%s" in %s)' % (k, v, u.fragment, target))
    # css url()
    for m in re.finditer(r'url\(([^)]+)\)', RAW[p]):
        v = m.group(1).strip('\'"')
        if v.startswith(('data:', '#', 'http')):
            if v.startswith('http'):
                external[urllib.parse.urlsplit(v).netloc] += 1
            continue
        n_links += 1
        if not (OUT / base / v).is_file():
            problems[p].append('BROKEN css url(%s)' % v)
    # labels and aria references
    ids = IDS[p]
    for el in SOUP[p].find_all(True):
        for k in ('aria-labelledby', 'aria-describedby', 'aria-controls', 'for'):
            v = el.get(k)
            if v:
                for one in v.split():
                    if one not in ids:
                        problems[p].append('REFERENCE %s="%s" has no element' % (k, one))
    seen = collections.Counter(el['id'] for el in SOUP[p].find_all(id=True))
    for i, c in seen.items():
        if c > 1:
            problems[p].append('DUPLICATE id "%s" ×%d' % (i, c))
    if not SOUP[p].find('html') or not SOUP[p].find('html').get('lang'):
        problems[p].append('no lang attribute on <html>')
    if not SOUP[p].title or not SOUP[p].title.get_text(strip=True):
        problems[p].append('no <title>')
    if len(SOUP[p].find_all('h1')) != 1:
        problems[p].append('h1 count: %d' % len(SOUP[p].find_all('h1')))
    for img in SOUP[p].find_all('img'):
        if img.get('alt') is None:
            problems[p].append('img without alt: %s' % str(img.get('src'))[:60])
    for k in ('localStorage', 'sessionStorage', 'document.cookie'):
        if k in RAW[p]:
            problems[p].append('uses %s' % k)

# ------------------------------------------------------------------ 3. parity across the five languages
SUF = {'en': '', 'uk': '-uk', 'fr': '-fr', 'el': '-el', 'de': '-de', 'es': '-es'}
HOME = {'en': 'index.html', 'uk': 'uk.html', 'fr': 'fr.html', 'el': 'el.html', 'de': 'de.html', 'es': 'es.html'}
LANGS = list(SUF)
FAMILIES = ['index', 'scoping', 'full-assessment', 'readiness', 'courses', 'method', 'research', 'about', 'consultation',
            'council', 'privacy-enquiries']


def name(base, l):
    return HOME[l] if base == 'index' else base + SUF[l] + '.html'


def norm(href):
    """Language-neutral form of a local link."""
    if re.match(r'^(mailto:|https?:)', href):
        return href
    u = urllib.parse.urlsplit(href)
    path = u.path
    for l, h in HOME.items():
        if path == h:
            path = 'HOME'
    if path in ('./', '.'):
        path = 'HOME'
    path = re.sub(r'-(uk|fr|el|de|es)\.html$', '.html', path)
    path = re.sub(r'_(EN|UA|FR|EL|DE|ES)\.pdf$', '_XX.pdf', path)
    return path + ('?' + u.query if u.query else '') + ('#' + u.fragment if u.fragment else '')


parity = []
expected = set()
# differences from the English page that are intended
EXPECTED = {('index', 'tags', 'span'),          # line "Translated from the English original" under the Director's message
            ('consultation', 'tags', 'a')}      # link to the authoritative English privacy notice
for base in FAMILIES + ['observatory']:
    langs = ['en', 'uk'] if base == 'observatory' else LANGS
    sig = {}
    for l in langs:
        s = SOUP[name(base, l)]
        body = BeautifulSoup(str(s.body), 'html.parser')
        # marks that exist only on translated pages by design: "EN" beside links to English-only pages, language marks
        # on foreign words, French ordinals and no-break groups, the note "translated from the English original"
        for el in body.select('span.lang-code, span.nlk-en, span[lang], sup, span.nb, .tr-note'):
            if el.name == 'span' and el.get('lang'):
                el.unwrap()
            else:
                el.decompose()
        tags = collections.Counter(el.name for el in body.find_all(True))
        ids = sorted(IDS[name(base, l)])
        links = collections.Counter(norm(a['href']) for a in body.find_all('a', href=True)
                                    if not (a.find_parent(class_='lang-list')))
        classes = collections.Counter(c for el in body.find_all(True) for c in (el.get('class') or []))
        empty = [str(el)[:70] for el in body.find_all(['p', 'li', 'h1', 'h2', 'h3', 'h4', 'dt', 'dd', 'td', 'th', 'label', 'button', 'a'])
                 if not el.get_text(strip=True) and not el.find(['img', 'svg', 'input']) and not el.get('aria-live')]
        sig[l] = dict(tags=tags, ids=ids, links=links, classes=classes, empty=empty, lang=s.html.get('lang'),
                      words=len(visible(s).get_text(' ').split()))
    ref = sig['en']
    for l in langs:
        if sig[l]['lang'] != l:
            problems[name(base, l)].append('html lang is "%s", expected "%s"' % (sig[l]['lang'], l))
        for e in sig[l]['empty']:
            problems[name(base, l)].append('EMPTY element: %s' % e)
        if l == 'en':
            continue
        for key in ('tags', 'links', 'classes'):
            a, b = ref[key], sig[l][key]
            diff = {k: (a.get(k, 0), b.get(k, 0)) for k in set(a) | set(b) if a.get(k, 0) != b.get(k, 0)}
            for k in list(diff):
                if (base, key, k) in EXPECTED or (key == 'links' and (k.startswith('https://eplo.int/') or (base == 'consultation' and k.startswith(('mailto:info@dsf-eplo.org?subject=', 'consultation.html'))))):
                    expected.add('%s %s: %s %s' % (name(base, l), key, k[:60], diff[k]))
                    del diff[k]
            if diff:
                problems[name(base, l)].append('PARITY %s differ from EN (en, %s): %s' % (key, l, dict(sorted(diff.items())[:12])))
        if ref['ids'] != sig[l]['ids']:
            problems[name(base, l)].append('PARITY ids differ from EN: only EN %s; only %s %s' % (
                sorted(set(ref['ids']) - set(sig[l]['ids']))[:10], l, sorted(set(sig[l]['ids']) - set(ref['ids']))[:10]))
    parity.append('%-16s elements %s  words %s' % (base, {l: sum(sig[l]['tags'].values()) for l in langs},
                                                  {l: sig[l]['words'] for l in langs}))

# English left in translated pages: same sentence (>= 6 words) as on the English page
for base in FAMILIES:
    en = {t.strip() for t in visible(SOUP[name(base, 'en')]).body.stripped_strings if len(t.split()) >= 6}
    for l in LANGS[1:]:
        same = [t.strip() for t in visible(own_words(name(base, l))[0]).body.stripped_strings if t.strip() in en]
        for t in same:
            if re.search(r'Paziuk|Doctrine, Comparative Practice|Principles and Method|Applications and Case Studies|Institute for Digital Society|CONSULTATION v1\.0|National University|Polytechnic|University of', t):
                continue    # names of people, the book title, the Institute's name, the fixed subject line of consultation
                            # emails; university names, which stay in English on the FR/EL/DE/ES pages for now
            problems[name(base, l)].append('UNTRANSLATED (same as EN): %s' % t[:110])

# Differences found on 26 November 2026 that wait for a decision of the Director. They are reported apart; anything else
# is new and must be explained before an upload.
KNOWN = [
    (r'^consultation-(uk|fr|el|de|es)\.html$', r'PARITY .*(rg-list|published-comments|div|script)',
     'Comment Register read from the service on the English page only (decision 3 of 11 October)'),
    (r'^(uk|fr|el|de|es)\.html$', r'PARITY .*(card|article|enquiry-materials|svc|option|more|sec-head|#enquiry|h3|li|\'p\'|\'a\'|\'n\')',
     'English home page only: two more service cards (Procurement & Vendor Control, Legal & Governance Design) and the materials enquiry'),
    (r'^index\.html$', r'FORBIDDEN appointed Director',
     'English home news item says "appointed Director" (rule of 6 October: "appointed as Director")'),
]
known = collections.defaultdict(list)
for p in PAGES:
    keep = []
    for msg in problems[p]:
        hit = next((why for pr, mr, why in KNOWN if re.search(pr, p) and re.search(mr, msg)), None)
        (known[why].append(p) if hit and (why := hit) else keep.append(msg))
    problems[p] = keep

print('pages: %d   local links and files checked: %d' % (len(PAGES), n_links))
print('external hosts referenced:', dict(external))
print('\n'.join(parity))
total = 0
for p in PAGES:
    if problems[p]:
        print('\n== %s' % p)
        seen = collections.Counter(problems[p])
        for msg, c in seen.items():
            total += 1
            print('  - %s%s' % (msg[:420], '  (×%d)' % c if c > 1 else ''))
print('\nKNOWN, awaiting a decision:')
for why, ps in known.items():
    print('  - %s: %s' % (why, ', '.join(sorted(set(ps)))))
print('\n%d new problem lines; %d known findings; %d intended differences between language versions set aside'
      % (total, sum(len(v) for v in known.values()), len(expected)))
