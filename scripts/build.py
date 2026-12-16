"""Build the static site into dist/ from data/site.json and data/publications.json.

Usage: python scripts/build.py
Pages: dist/index.html (English), dist/th/index.html (Thai), sitemap.xml, robots.txt.
"""
import datetime, html, json, os, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
S = json.loads((ROOT / "data/site.json").read_text(encoding="utf-8"))
import hashlib
PV = hashlib.md5((ROOT / "assets/portrait.jpg").read_bytes()).hexdigest()[:8]  # cache-buster for the photo
ICONS = json.loads((ROOT / "scripts/icons.json").read_text(encoding="utf-8"))  # logos from Simple Icons (simpleicons.org)
PUBS = json.loads((ROOT / "data/publications.json").read_text(encoding="utf-8"))
SITE_URL = (os.environ.get("SITE_URL") or S.get("site_url") or "").rstrip("/")
TODAY = datetime.date.today()
ORDER = ["implant", "digital", "gero", "bio", "misc"]
ME = "Kamnoedboon"

UI = {
 "en": dict(lang="en", other="th", other_label="ภาษาไทย", other_href="th/index.html", home="./",
   nav=[("about", "About"), ("patients", "For patients"), ("research", "Research"), ("publications", "Publications"), ("education", "Education"), ("contact", "Contact")],
   pubs="Publications", pubs_lead="Peer-reviewed papers and other work, newest first. New papers are added automatically from PubMed and ORCID.",
   all="All", search="Search titles, journals or authors", new="New", n_pubs="publications", n_first="as first author", n_since="publishing since",
   patients="For patients", patients_lead="Areas of care", patients_intro="Treatment that combines current evidence with modern digital techniques.", patients_note="Clinic location and appointment details: to be added.",
   research="Research themes", papers="papers", education="Education", reviewer="Peer reviewer for", contact="Contact and profiles",
   email="Email", legend="* Equal contribution as first author. ** Corresponding author.",
   updated="Publication list checked", auto="updated automatically from PubMed and ORCID", old="Previous site",
   none="No publications match your search.", desc_tail="Dentist and researcher in implant dentistry, digital dentistry, CAD-CAM dentures and geriatric dentistry."),
 "th": dict(lang="th", other="en", other_label="English", other_href="../index.html", home="./",
   nav=[("about", "เกี่ยวกับ"), ("patients", "สำหรับผู้ป่วย"), ("research", "งานวิจัย"), ("publications", "ผลงานตีพิมพ์"), ("education", "การศึกษา"), ("contact", "ติดต่อ")],
   pubs="ผลงานตีพิมพ์", pubs_lead="บทความวิจัยและผลงานอื่น ๆ เรียงจากใหม่ไปเก่า ผลงานใหม่จะถูกเพิ่มโดยอัตโนมัติจาก PubMed และ ORCID",
   all="ทั้งหมด", search="ค้นหาชื่อบทความ วารสาร หรือผู้แต่ง", new="ใหม่", n_pubs="ผลงานตีพิมพ์", n_first="ผลงานในฐานะผู้แต่งลำดับแรก", n_since="เริ่มตีพิมพ์ตั้งแต่",
   patients="สำหรับผู้ป่วย", patients_lead="ขอบเขตการรักษา", patients_intro="การรักษาที่ผสานหลักฐานทางวิทยาศาสตร์ล่าสุดเข้ากับเทคนิคดิจิทัลที่ทันสมัย", patients_note="สถานที่และการนัดหมาย: จะเพิ่มภายหลัง",
   research="หัวข้องานวิจัย", papers="ผลงาน", education="การศึกษา", reviewer="ผู้ทรงคุณวุฒิพิจารณาบทความให้กับวารสาร", contact="ติดต่อและโปรไฟล์",
   email="อีเมล", legend="* ผู้แต่งลำดับแรกร่วม ** ผู้ประพันธ์บรรณกิจ",
   updated="ตรวจสอบรายการผลงานล่าสุด", auto="อัปเดตอัตโนมัติจาก PubMed และ ORCID", old="เว็บไซต์เดิม",
   none="ไม่พบผลงานที่ตรงกับคำค้นหา", desc_tail="ทันตแพทย์และนักวิจัยด้านทันตกรรมรากเทียม ทันตกรรมดิจิทัล ฟันเทียม CAD-CAM และทันตกรรมผู้สูงอายุ"),
}
TH_MONTHS = ["มกราคม", "กุมภาพันธ์", "มีนาคม", "เมษายน", "พฤษภาคม", "มิถุนายน", "กรกฎาคม", "สิงหาคม", "กันยายน", "ตุลาคม", "พฤศจิกายน", "ธันวาคม"]

e = lambda s: html.escape(str(s), quote=True)


def fmt_date(d, lang):
    return f"{d.day} {TH_MONTHS[d.month-1]} {d.year + 543}" if lang == "th" else d.strftime("%-d %B %Y")


def authors_html(auths):
    out = []
    for a in auths:
        out.append(f"<b>{e(a)}</b>" if a.startswith(ME) else e(a))
    if len(out) > 1:
        return ", ".join(out[:-1]) + ", &amp; " + out[-1]
    return out[0]


def is_first(p):
    a = p["authors"]
    return a[0].startswith(ME) or (len(a) > 1 and a[1].startswith(ME) and "*" in a[0] and "*" in a[1])


def is_new(p):
    try:
        return (TODAY - datetime.date.fromisoformat(p.get("added", "2000-01-01"))).days <= 120 and p.get("added") != "seed"
    except ValueError:
        return False


def pub_html(p, u):
    src = f"<i>{e(p['journal'])}</i>"
    if p.get("volume"):
        src += f", <i>{e(p['volume'])}</i>"
        if p.get("issue"):
            src += f"({e(p['issue'])})" if not p["issue"].lower().startswith("suppl") else f" {e(p['issue'])}"
    if p.get("pages"):
        src += f", {e(p['pages'])}"
    src += "."
    if p.get("note"):
        src += f" {e(p['note'])}."
    link = p.get("url") or ""
    label = f"doi.org/{p['doi']}" if p.get("doi") else link.replace("https://", "")
    badge = f'<span class="new">{u["new"]}</span>' if is_new(p) else ""
    search = " ".join([p["title"], p["journal"], " ".join(p["authors"]), str(p["year"])]).lower()
    return (f'<li data-t="{e(p["topic"])}" data-s="{e(search)}">{badge}'
            f'<p class="ti"><a href="{e(link)}">{e(p["title"])}</a></p>'
            f'<p class="au">{authors_html(p["authors"])} ({e(p["year"])}).</p>'
            f'<p class="so">{src} <a class="doi" href="{e(link)}">{e(label)}</a></p></li>')


def sort_key(p):
    return (-int(p["year"]), -(int(p["pages"].strip("e").split("–")[0]) if p.get("pages", "").strip("e").split("–")[0].isdigit() else 0))


def implant_svg(lang):
    L = {'en': ('crown', 'implant', 'bone'), 'th': ('ครอบฟัน', 'รากเทียม', 'กระดูก')}[lang]
    # Illustration: crown on an implant in bone, gum line, scan grid behind (digital dentistry).
    return f'''<svg class="art" viewBox="0 0 420 460" role="img" aria-label="Illustration of a dental crown on an implant in bone">
<defs>
<linearGradient id="cr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#d9e6e8"/></linearGradient>
<linearGradient id="ti" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9fb1b6"/><stop offset=".45" stop-color="#eef3f4"/><stop offset="1" stop-color="#7d9096"/></linearGradient>
<linearGradient id="bn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3d7c6"/><stop offset="1" stop-color="#e5bba3"/></linearGradient>
<pattern id="gr" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#ffffff" stroke-opacity=".12"/></pattern>
<clipPath id="cc"><circle cx="210" cy="230" r="200"/></clipPath>
</defs>
<circle cx="210" cy="230" r="200" fill="var(--circ)"/>
<g clip-path="url(#cc)">
<rect width="420" height="460" fill="url(#gr)"/>
<path d="M0 262 C90 236 140 250 210 246 C290 242 340 232 420 256 V460 H0Z" fill="var(--pink)" opacity=".85"/>
<path d="M0 292 C100 272 150 282 210 280 C280 278 330 270 420 290 V460 H0Z" fill="url(#bn)"/>
<g fill="#d9a88d" opacity=".55"><circle cx="70" cy="340" r="9"/><circle cx="120" cy="392" r="6"/><circle cx="320" cy="350" r="10"/><circle cx="350" cy="410" r="7"/><circle cx="96" cy="430" r="11"/><circle cx="300" cy="436" r="8"/></g>
<g>
<path d="M186 262 H234 L230 300 H190Z" fill="url(#ti)"/>
<path d="M188 300 H232 L226 420 Q210 438 194 420Z" fill="url(#ti)"/>
<g stroke="#6f8389" stroke-width="3" stroke-linecap="round">
<path d="M186 318 L234 312"/><path d="M187 336 L233 330"/><path d="M188 354 L232 348"/><path d="M189 372 L231 366"/><path d="M190 390 L230 384"/><path d="M192 408 L228 402"/></g>
</g>
<path d="M138 150 C138 110 160 96 182 104 C196 109 204 112 210 112 C216 112 224 109 238 104 C260 96 282 110 282 150 C282 200 264 240 248 262 H172 C156 240 138 200 138 150Z" fill="url(#cr)"/>
<path d="M150 154 C160 124 176 120 190 130" fill="none" stroke="#ffffff" stroke-width="6" stroke-linecap="round" opacity=".9"/>
<path d="M248 262 C264 240 282 200 282 150 C282 132 277 120 270 112 C274 170 258 226 232 262Z" fill="#b9cdd1" opacity=".6"/>
</g>
<g font-family="Inter, IBM Plex Sans Thai, sans-serif" font-size="13" fill="#ffffff">
<path d="M282 140 L330 118" stroke="#ffffff" stroke-opacity=".7"/><text x="334" y="116">{L[0]}</text>
<path d="M234 340 L318 330" stroke="#ffffff" stroke-opacity=".7"/><text x="322" y="334">{L[1]}</text>
<path d="M96 300 L52 186" stroke="#ffffff" stroke-opacity=".7"/><text x="22" y="178">{L[2]}</text>
</g>
</svg>'''


def page(lang):
    u = UI[lang]
    T = lambda d: d[lang]
    pubs = sorted(PUBS, key=sort_key)
    counts = {k: sum(1 for p in pubs if p["topic"] == k) for k in ORDER}
    n_first = sum(1 for p in pubs if is_first(p))
    since = min(int(p["year"]) for p in pubs)
    since_label = since + 543 if lang == "th" else since
    name, other_name = T(S["name"]), S["name"]["th" if lang == "en" else "en"]
    full = f"{S['name']['en']}, DDS, PhD" if lang == "en" else f"{S['title']['th']} {S['name']['th']}"
    desc = f"{full} ({other_name}). {T(S['affiliation'])}. {u['desc_tail']}"
    here = f"{SITE_URL}/" + ("th/" if lang == "th" else "")
    canon = ""
    if SITE_URL:
        canon = (f'<link rel="canonical" href="{e(here)}">'
                 f'<link rel="alternate" hreflang="en" href="{e(SITE_URL)}/">'
                 f'<link rel="alternate" hreflang="th" href="{e(SITE_URL)}/th/">'
                 f'<link rel="alternate" hreflang="x-default" href="{e(SITE_URL)}/">'
                 f'<meta property="og:url" content="{e(here)}">'
                 f'<meta property="og:image" content="{e(SITE_URL)}/assets/portrait.jpg?v={PV}">')
    ld = {
        "@context": "https://schema.org", "@type": "Person",
        "name": S["name"]["en"], "alternateName": [S["name"]["th"], "อ.ทพ.ดร. ปรวิชญ์ กำเนิดบุญ", "อ.ทพ.ดร.ปรวิชญ์ กำเนิดบุญ", "Porawit K."],
        "honorificSuffix": "DDS, PhD", "jobTitle": "Dentist and researcher",
        "worksFor": {"@type": "CollegeOrUniversity", "name": "Faculty of Dentistry, Chulalongkorn University"},
        "alumniOf": [{"@type": "CollegeOrUniversity", "name": "University of Zurich"}, {"@type": "CollegeOrUniversity", "name": "Chulalongkorn University"}],
        "knowsAbout": ["Implant dentistry", "Digital dentistry", "CAD-CAM complete dentures", "Geriatric dentistry", "Dental pulp regeneration"],
        "identifier": f"https://orcid.org/{S['orcid']}",
        "sameAs": [l[1] for l in S["links"]] + [S["old_site"]],
    }
    if SITE_URL:
        ld["url"] = SITE_URL + "/"
        ld["image"] = SITE_URL + "/assets/portrait.jpg?v=" + PV
    nav = "".join(f'<a href="#{k}">{e(v)}</a>' for k, v in u["nav"])
    chips = f'<button type="button" class="chip on" data-f="all">{u["all"]} <span>{len(pubs)}</span></button>' + "".join(
        f'<button type="button" class="chip" data-f="{k}">{e(T(S["topics"][k]))} <span>{counts[k]}</span></button>' for k in ORDER if counts[k])
    groups = "".join(
        f'<section class="grp" data-g="{k}"><h3>{e(T(S["topics"][k]))}</h3><ol>' + "".join(pub_html(p, u) for p in pubs if p["topic"] == k) + "</ol></section>"
        for k in ORDER if counts[k])
    themes = "".join(
        f'<div class="th"><span class="bar" style="--w:{round(100*counts[k]/max(counts.values()))}%"></span><b>{counts[k]}</b> {u["papers"]}<h3>{e(T(S["topics"][k]))}</h3></div>'
        for k in ORDER[:4])
    edu = "".join(f'<li><b>{e(T(x)[0])}</b><span>{e(T(x)[1])}</span>' + (f'<small>{e(T(x)[2])}</small>' if T(x)[2] else "") + "</li>" for x in S["education"])
    rev = "".join(f"<li>{e(j)}</li>" for j in S["reviewer"])
    def icon(n):
        i = ICONS.get(n)
        return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#{i["hex"]}" d="{i["d"]}"/></svg>' if i else ""
    links = "".join(f'<a class="pl" href="{e(h)}">{icon(n)}{e(n)}</a>' for n, h in S["links"])
    care = "".join(f"<li><b>{e(t)}</b><span>{e(d)}</span></li>" for t, d in T(S["care"]))
    para = e(T(S["bio"]))
    css = (ROOT / "scripts/style.css").read_text(encoding="utf-8")
    js = (ROOT / "scripts/site.js").read_text(encoding="utf-8")
    return f'''<!DOCTYPE html>
<html lang="{lang}" data-palette="{e(S.get('palette', 'teal'))}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)} | {e(other_name)}</title>
<meta name="claude:search" content="Personal academic website of a dentist and researcher, with a bio, research themes, a searchable publication list grouped by topic, education, peer review roles and profile links. Clean white design with black text and blue highlights. Also called an academic homepage or researcher profile.">
<meta name="description" content="{e(desc)}">{f'<meta name="google-site-verification" content="{e(S["google_site_verification"])}">' if S.get("google_site_verification") else ""}
<meta name="author" content="{e(S['name']['en'])}">
<meta property="og:type" content="profile">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:locale" content="{'th_TH' if lang == 'th' else 'en_US'}">
{canon}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@600;800&family=Inter:wght@400;600&family=IBM+Plex+Sans+Thai:wght@400;600&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{css}</style>
</head>
<body class="l-{lang}">
<header class="top"><nav class="scroll"><a class="me" href="#about">{e(S['name']['en'])} <span lang="th">({e(S['title']['th'])} {e(S['name']['th'])})</span></a>{nav}<a class="lang" href="{u['other_href']}" hreflang="{u['other']}" lang="{u['other']}">{u['other_label']}</a></nav></header>
<main>
<section id="about" class="hero band">
<div class="wrap hero-in">
<div class="intro">
<p class="aff">{e(T(S['affiliation']))}</p>
<h1>{e(name) + '<span>' + e(S['title']['en']) + '</span>' if lang == 'en' else e(S['title']['th'] + ' ' + name)}</h1>
<p class="alt">{e(S['title']['th'] + ' ' + other_name if lang == 'en' else S['name']['en'] + ', DDS, PhD')}</p>
<p class="lead">{e(T(S['lead']))}</p>
<p class="bio">{para}</p>
<div class="links">{links}</div>
</div>
<figure class="ph"><img src="{'../' if lang == 'th' else ''}assets/portrait.jpg?v={PV}" width="720" height="720" alt="{e(full)}"></figure>
</div>
<div class="wrap stats">
<div><b>{len(pubs)}</b>{u['n_pubs']}</div>
<div><b>{since_label}</b>{u['n_since']}</div>
</div>
</section>
<section id="patients" class="band pat">
<div class="wrap two">
<div><h2>{u['patients']}</h2><p class="pi">{e(T(S['care_intro']))}</p></div>
<ul class="care">{care}</ul>
</div>
</section>
<section id="research" class="band">
<div class="wrap"><h2>{u['research']}</h2><div class="themes">{themes}</div></div>
</section>
<section id="publications" class="band pubs">
<div class="wrap">
<h2>{u['pubs']}</h2>
<p class="muted">{u['pubs_lead']}</p>
<div class="tools"><label class="sr" for="q">{u['search']}</label><input id="q" type="search" placeholder="{u['search']}" autocomplete="off">
<div class="chips scroll" role="group">{chips}</div></div>
{groups}
<p id="none" class="muted" hidden>{u['none']}</p>
<p class="legend">{u['legend']}</p>
</div>
</section>
<section id="education" class="band edu">
<div class="wrap two">
<div><h2>{u['education']}</h2><ol class="tl">{edu}</ol></div>
<div><h2>{u['reviewer']}</h2><ul class="rev">{rev}</ul></div>
</div>
</section>
</main>
<footer id="contact" class="band foot">
<div class="wrap">
<h2>{u['contact']}</h2>
<div class="links">{links}</div>
<p class="small">{u['updated']}: {fmt_date(TODAY, lang)}, {u['auto']}. · <a href="{e(S['old_site'])}">{u['old']}</a> · <a href="{u['other_href']}" hreflang="{u['other']}">{u['other_label']}</a></p>
</div>
</footer>
<script>{{{js}}}</script>
</body>
</html>
'''


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "th").mkdir(parents=True)
    (DIST / "index.html").write_text(page("en"), encoding="utf-8")
    (DIST / "th/index.html").write_text(page("th"), encoding="utf-8")
    (DIST / ".nojekyll").write_text("")
    shutil.copytree(ROOT / "assets", DIST / "assets")
    if SITE_URL:
        d = TODAY.isoformat()
        (DIST / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' +
            "".join(f'<url><loc>{SITE_URL}/{p}</loc><lastmod>{d}</lastmod>'
                    f'<xhtml:link rel="alternate" hreflang="en" href="{SITE_URL}/"/><xhtml:link rel="alternate" hreflang="th" href="{SITE_URL}/th/"/></url>\n'
                    for p in ["", "th/"]) + "</urlset>\n", encoding="utf-8")
        (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    if (ROOT / "CNAME").exists():
        shutil.copy(ROOT / "CNAME", DIST / "CNAME")
    print("built", len(PUBS), "publications into", DIST)


if __name__ == "__main__":
    main()
