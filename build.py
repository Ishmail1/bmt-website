# Static site generator for the BMT coded preview. Run: python3 build.py
import csv, re, html, os, glob, json, hashlib, subprocess, datetime, shutil
from PIL import Image
V='mkt3'  # cache-bust tag for style.css / site.js (audit and room-builder rebuild)
PHONE='020 3909 8200'; TEL='tel:+442039098200'; EMAIL='email@businessmovers.tech'
# Email is never written into the HTML (anti-scraping): pages carry an encoded data-k (reverse(base64(reverse(address)))) that site.js
# turns into a mailto link on load. Without JS the link reads 'email us via the contact form' and points at /contact/.
import base64 as _b64
EK=_b64.b64encode(EMAIL[::-1].encode()).decode()[::-1]
def elink(cls='',text='Email us via the contact form'): return f'<a class="eml{(" "+cls) if cls else ""}" href="/contact/" data-k="{EK}">{text}</a>'
ADDR='1st Floor, 1 Bastwick Street, London, EC1V 3NU'
SITE='https://www.businessmoverstechnology.com'  # canonical origin (www is the GitHub Pages custom domain; apex redirects to it)
# Contact form endpoint (FormSubmit private form key, delivers to email@businessmovers.tech) is deliberately NOT in the HTML: site.js assembles it at submit time (anti-spam).
GA_ID='G-D9LSB6NF4L'  # Google Analytics 4 (Consent Mode v2: everything denied until the visitor accepts analytics cookies).
# gtag.js is injected async on window load (consent defaults + config are queued in dataLayer first) so it doesn't compete with the hero/LCP.
SOCIAL_URLS=['https://www.instagram.com/businessmovers.tech/','https://www.youtube.com/@Businessmoverstechnology','https://www.linkedin.com/company/business-movers-technology']

# ---------- images: WebP variants (generated with Pillow, cached in assets/w/) + <picture> with the original as fallback
WEBP_W=(480,800,1200,1600,2000)
_dims={}
def dims(src):
    """Intrinsic (width, height) of a root-absolute asset path such as /assets/img/x.jpg."""
    if src not in _dims: _dims[src]=Image.open(src.lstrip('/')).size
    return _dims[src]
def webp_set(src, widths=WEBP_W):
    f=src.lstrip('/'); w0,h0=dims(src)
    out=[]
    for w in sorted({w for w in widths if w<w0}|{w0}):
        dst='assets/w/'+os.path.splitext(f[len('assets/'):])[0]+f'-{w}.webp'
        if not os.path.exists(dst) or os.path.getmtime(dst)<os.path.getmtime(f):
            os.makedirs(os.path.dirname(dst),exist_ok=True)
            im=Image.open(f); alpha=im.mode in ('RGBA','LA','P')
            im=im.convert('RGBA' if alpha else 'RGB')
            if w!=w0: im=im.resize((w,round(h0*w/w0)),Image.LANCZOS)
            im.save(dst,'WEBP',quality=85 if alpha else 78,method=6)
        out.append(f'/{dst} {w}w')
    return ', '.join(out)
def pic(src, alt, sizes='100vw', cls='', lazy=True, high=False, widths=WEBP_W, attrs=''):
    """<picture>: WebP srcset + sizes, original JPG/PNG as the <img> fallback, intrinsic width/height always set.
    lazy=True for anything below the fold; high=True (eager + fetchpriority=high) for the LCP hero."""
    w,h=dims(src)
    return (f'<picture><source type="image/webp" srcset="{webp_set(src,widths)}" sizes="{sizes}">'
            f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{src}" alt="{alt}" width="{w}" height="{h}"'
            f'{" loading=\"lazy\" decoding=\"async\"" if lazy and not high else ""}{" fetchpriority=\"high\"" if high else ""}{attrs}></picture>')
def icon(src, alt='', lazy=True, cls='', px=64):
    """Small fixed-size image (icon/logo): single WebP at its own size; px = rendered CSS width, for sizes."""
    return pic(src, alt, f'{px}px', cls, lazy, widths=())

# ---------- structured data (JSON-LD, schema.org)
ORG_ID=SITE+'/#organization'
ORG={'@type':'LocalBusiness','@id':ORG_ID,'name':'Business Movers Technology','alternateName':'BMT','url':SITE+'/',
 'logo':{'@type':'ImageObject','url':SITE+'/assets/img/icon-512.png','width':512,'height':512},
 'image':SITE+'/assets/img/home-hero.jpg',
 'description':'Workplace technology partner. Connectivity, IT, audio visual and meeting spaces for businesses across London.',
 'telephone':'+44 20 3909 8200',
 'address':{'@type':'PostalAddress','streetAddress':'1st Floor, 1 Bastwick Street','addressLocality':'London','postalCode':'EC1V 3NU','addressCountry':'GB'},
 'areaServed':{'@type':'City','name':'London'},'sameAs':SOCIAL_URLS}
WEBSITE={'@type':'WebSite','@id':SITE+'/#website','url':SITE+'/','name':'Business Movers Technology','inLanguage':'en-GB','publisher':{'@id':ORG_ID}}
def crumbs(*items):
    """BreadcrumbList from (name, root-absolute path) pairs, Home first."""
    return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i,'name':html.unescape(n),'item':SITE+p} for i,(n,p) in enumerate((('Home','/'),)+items,1)]}
def jsonld(extra=()):
    d={'@context':'https://schema.org','@graph':[ORG,*extra]}
    return '<script type="application/ld+json">'+json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'

def ph(s):
    """Publishable text only: drop any field that is a placeholder, and strip
    [PLACEHOLDER ...] / [CONFIRM ...] markers (plus any bracketed aside containing one)."""
    s=(s or '').strip()
    if s.startswith('[PLACEHOLDER'): return ''
    s=re.sub(r'\s*\([^()]*\[(?:PLACEHOLDER|CONFIRM)[^\]]*\][^()]*\)', '', s)
    s=re.sub(r'\s*\[(?:PLACEHOLDER|CONFIRM)[^\]]*\]', '', s)
    return s.strip()

IG='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.2c3.2 0 3.6 0 4.8.1 1.2.1 1.8.2 2.2.4.6.2 1 .5 1.4.9.4.4.7.8.9 1.4.2.4.4 1 .4 2.2.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 1.2-.2 1.8-.4 2.2-.2.6-.5 1-.9 1.4-.4.4-.8.7-1.4.9-.4.2-1 .4-2.2.4-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-1.2-.1-1.8-.2-2.2-.4-.6-.2-1-.5-1.4-.9-.4-.4-.7-.8-.9-1.4-.2-.4-.4-1-.4-2.2C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8c.1-1.2.2-1.8.4-2.2.2-.6.5-1 .9-1.4.4-.4.8-.7 1.4-.9.4-.2 1-.4 2.2-.4C8.4 2.2 8.8 2.2 12 2.2zm0 4.8a5 5 0 100 10 5 5 0 000-10zm0 8.2a3.2 3.2 0 110-6.4 3.2 3.2 0 010 6.4zm5.2-9.6a1.2 1.2 0 100 2.4 1.2 1.2 0 000-2.4z"/></svg>'
YT='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M23.5 6.2a3 3 0 00-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 00.5 6.2 31 31 0 000 12a31 31 0 00.5 5.8 3 3 0 002.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 002.1-2.1A31 31 0 0024 12a31 31 0 00-.5-5.8zM9.6 15.6V8.4l6.3 3.6-6.3 3.6z"/></svg>'
LI='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.4 20.5h-3.6v-5.6c0-1.3 0-3-1.8-3s-2.1 1.4-2.1 2.9v5.7H9.3V9h3.4v1.6h.1c.5-.9 1.6-1.8 3.4-1.8 3.6 0 4.3 2.4 4.3 5.5v6.2zM5.3 7.4a2.1 2.1 0 110-4.2 2.1 2.1 0 010 4.2zM7.1 20.5H3.5V9h3.6v11.5zM22.2 0H1.8C.8 0 0 .8 0 1.7v20.6c0 .9.8 1.7 1.8 1.7h20.4c1 0 1.8-.8 1.8-1.7V1.7C24 .8 23.2 0 22.2 0z"/></svg>'
SOCIAL=f'''<div class="socials">
<a href="https://www.instagram.com/businessmovers.tech/" target="_blank" rel="noopener" aria-label="Instagram">{IG}</a>
<a href="https://www.youtube.com/@Businessmoverstechnology" target="_blank" rel="noopener" aria-label="YouTube">{YT}</a>
<a href="https://www.linkedin.com/company/business-movers-technology" target="_blank" rel="noopener" aria-label="LinkedIn">{LI}</a></div>'''

# Clean URLs: every page is <slug>/index.html, linked root-absolute with a trailing slash (no GitHub redirect)
URL={'index':'/','about':'/about-us/','services':'/services/','projects':'/projects/','contact':'/contact/',
 'room-builder':'/room-builder/','privacy-policy':'/privacy-policy/','accessibility-statement':'/accessibility-statement/'}
def purl(s): return f'/projects/{s}/'
# Cookie consent banner (UK ICO: Accept and Reject equally prominent). Hidden unless the head script adds .cc-ask (no stored choice) or 'Cookie settings' reopens it.
CONSENT='''<div class="cc" id="cc" role="region" aria-label="Cookie consent"><p>We use analytics cookies to understand how visitors find and use our site. No advertising cookies.</p>
<div class="cc-b"><button type="button" class="cc-btn" data-cc="granted">Accept</button><button type="button" class="cc-btn" data-cc="denied">Reject</button><a class="cc-l" href="/privacy-policy/#cookies">Privacy policy</a></div></div>'''
NAV=[('/','Home'),('/room-builder/','Room Builder'),('/services/','Services'),('/projects/','Projects'),('/about-us/','About'),('/contact/','Contact')]
def header(cur):
    items=''.join(f'<li><a href="{h}"{" aria-current=\"page\"" if h==cur else ""}>{t}</a></li>' for h,t in NAV)
    return f'''<a href="#main" class="skip">Skip to content</a>{CONSENT}
<header class="site-header">
<nav class="nav" aria-label="Main">
<a class="brand" href="/" aria-label="Business Movers Technology home">{pic('/assets/img/bmt-logo-white.png','BMT','(max-width:960px) 90px, 116px',lazy=False,widths=(240,400))}<span>Business<br>Movers<br>Technology</span></a>
<a class="btn btn-blue mbook" href="/contact/">Book</a>
<button class="burger" aria-label="Menu" aria-expanded="false" aria-controls="menu"><i></i><i></i><i></i></button>
<ul class="menu" id="menu">{items}<li class="cta"><a class="btn btn-blue" href="/contact/">Book a Consultation</a></li>
<li class="mcontact"><a href="{TEL}">{PHONE}</a><a href="/contact/#contact-form">Send a message</a></li></ul>
</nav></header><div id="main"></div>'''

FOOTER=f'''<footer class="site-footer"><div class="container">
<div class="fgrid">
<div>{pic('/assets/img/bmt-logo-white.png','BMT','100px',widths=(240,400))}<p>Workplace technology partner. Connectivity, IT, audio visual and meeting spaces for businesses across London</p>{SOCIAL}</div>
<div><h2 class="fh">SERVICES</h2><ul><li><a href="/services/#digital-infrastructure">Digital Infrastructure</a></li><li><a href="/services/#it-support">IT Support</a></li><li><a href="/services/#audio-visual">Audio Visual</a></li><li><a href="/services/#meeting-space">Meeting Space</a></li></ul></div>
<div><h2 class="fh">COMPANY</h2><ul><li><a href="/about-us/">About</a></li><li><a href="/room-builder/">Room Builder</a></li><li><a href="/projects/">Projects</a></li><li><a href="/contact/">Contact</a></li><li><a href="/privacy-policy/">Privacy Policy</a></li><li><button type="button" class="cookie-settings">Cookie settings</button></li><li><a href="/accessibility-statement/">Accessibility</a></li></ul></div>
<div><h2 class="fh">CONTACT</h2><ul><li><a href="{TEL}">{PHONE}</a></li><li><a href="/contact/#contact-form">Send a message</a></li><li>1st Floor, 1 Bastwick Street<br>London, EC1V 3NU</li><li style="margin-top:16px"><a class="btn btn-blue" href="/contact/">Book a Consultation</a></li></ul></div>
</div>
<div class="fbottom"><span>© 2026 BMT - Business Movers Tech</span><span>London - United Kingdom</span></div>
</div></footer>
<div class="sticky-cta"><a class="btn btn-blue" href="/contact/">Book a Consultation</a><a class="btn btn-navy" href="{TEL}">Call us</a></div>
<div class="ask-human" id="ask-human">
<button type="button" class="ask-human-btn" aria-expanded="false" aria-controls="ask-human-panel" aria-label="Talk to a human"><span>Talk to a human</span></button>
<div class="ask-human-panel" id="ask-human-panel" hidden role="dialog" aria-label="Talk to a human">
<p>Want to speak to someone in the team? Send a message or call us — no chat account needed.</p>
<a class="btn btn-blue" href="/contact/#contact-form">Send a message</a>
<a class="btn btn-navy" href="{TEL}">Call {PHONE}</a>
</div></div>
<script src="/assets/site.js?v={V}"></script></body></html>'''

def head(title, desc, og='assets/img/home-hero.jpg', path='', ld=()):
    url=f'{SITE}{path}'; ow,oh=dims('/'+og)
    return f'''<!doctype html><html lang="en-GB" class="no-js"><head><meta charset="utf-8">
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}
(function(d){{var c;try{{c=localStorage.getItem("bmt_consent")}}catch(e){{}}
d.className=d.className.replace("no-js","js")+(c==="granted"||c==="denied"?"":" cc-ask");
gtag("consent","default",{{analytics_storage:"denied",ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",wait_for_update:500}});
if(c==="granted")gtag("consent","update",{{analytics_storage:"granted"}})}})(document.documentElement);
gtag("js",new Date());gtag("config","{GA_ID}",{{allow_google_signals:false,allow_ad_personalization_signals:false}});
addEventListener("load",function(){{var s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id={GA_ID}";document.head.appendChild(s)}})</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title><meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="en_GB"><meta property="og:site_name" content="Business Movers Technology"><meta property="og:url" content="{url}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{html.escape(desc)}"><meta property="og:image" content="{SITE}/{og}"><meta property="og:image:width" content="{ow}"><meta property="og:image:height" content="{oh}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0A2A5E">
<link rel="preload" href="/assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/assets/img/icon-96.png" type="image/png" sizes="96x96"><link rel="icon" href="/assets/img/icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css?v={V}">
{jsonld(ld)}</head><body>'''

def page_hero(t, img, sub=''):
    return f'<section class="page-hero">{pic("/assets/img/"+img,"",cls="bg",high=True)}<div class="container"><h1>{t}</h1>{f"<p>{sub}</p>" if sub else ""}</div></section>'

CTA=f'''<section class="cta-band"><div class="container reveal"><h2>Let's build better technology together</h2>
<p>Talk to our team about your next workplace technology project.</p>
<div class="ctas"><a class="btn btn-blue" href="/contact/">Book a Consultation</a><a class="btn btn-outline" href="{TEL}">Call {PHONE}</a></div></div></section>'''

# ---------- project data
P=list(csv.DictReader(open('/workspace/studio-prep/cms-projects.csv',encoding='utf-8')))
P.sort(key=lambda r:int(r['order']))
SEO={'carwow-hq':('Carwow HQ AV Installation | BMT Projects','Complete audio visual installation and event space technology for Carwow’s London HQ at Bressenden Place, delivered in three weeks.'),
'vr-capital':('VR Capital Boardroom AV & Zoom Rooms | BMT','Meeting room and boardroom AV for VR Capital: ultra-wide display, Yealink video, Nureva audio, touchscreen collaboration and Zoom Rooms.'),
'garden-court-chambers':('Garden Court Chambers Meeting Room AV | BMT','Meeting room AV and an open-space audio visual solution for Garden Court Chambers, designed, installed and supported by BMT.'),
'venner':('Venner AV Installation with Crestron | BMT','AV installation with Crestron control for Venner, designed, installed and supported by Business Movers Technology.'),
'wild':('Wild Meeting Room & Event Space AV | BMT','Meeting room AV and an event space solution for Wild, designed, installed and supported by Business Movers Technology.'),
'gridworks':('Gridworks Full AV Installation | BMT Projects','Full AV installation for Gridworks, including meeting room display technology, designed and installed by Business Movers Technology, with ongoing support.'),
'preston-turnbull':('Preston Turnbull Teams Rooms & AV | BMT','Microsoft Teams Rooms, interactive displays and room booking that improved teamwork and client meetings at Preston Turnbull.'),
'menzies-aviation':('Menzies Aviation Heathrow Teams Rooms | BMT','A consistent Microsoft Teams Rooms experience across three meeting rooms and two offices at Menzies Aviation’s Heathrow operation.'),
'mfb-solicitors':('MFB Solicitors Listed-Building AV | BMT','Four video conferencing rooms and a divisible event space inside Grade II listed Fishmongers’ Hall, with minimal wall fixings.')}
ALT={'carwow-hq':['Long boardroom table with blue chairs facing a wall-mounted display at Carwow’s London HQ','Carwow HQ boardroom with blue chairs, a wall display and glazed walls','Corner meeting room at Carwow HQ with a ceiling-hung display above a dark meeting table','Carwow meeting room with a teal feature wall, wall display and table touch panel','Carwow meeting room with a display on a dark wall and a curved timber table','Carwow meeting room with a wall display beside a branded event banner'],
'vr-capital':['VR Capital boardroom with an oval timber table, ultra-wide display and colourful artwork','VR Capital meeting room with a long table and wall-mounted display','VR Capital breakout lounge with sofas and a wall-mounted display','VR Capital lounge area with sofas, slatted ceiling and large windows','VR Capital meeting room with display, slatted ceiling and boardroom table'],
'garden-court-chambers':['Wood-panelled room at Garden Court Chambers with displays, conference tables and a fireplace'],
'venner':['Venner meeting room with two large wall displays above a long white table'],
'wild':['Wild event space with a projection screen, colourful seating and blue carpet'],
'gridworks':['Gridworks meeting room with a wall display above a long boardroom table'],
'preston-turnbull':['Preston Turnbull meeting room with a large display, video bar and table touch panel','Preston Turnbull reception desk with illuminated logo','Preston Turnbull meeting room with a room booking panel by the door','Preston Turnbull room with a large display in front of windows with a city view','Preston Turnbull meeting room with a wide interactive display and white table','Preston Turnbull meeting room with an interactive display on a floor stand','Preston Turnbull meeting room with a display on a dark feature wall','Long Preston Turnbull meeting room with a display at the far end','Preston Turnbull meeting room table leading to a wall display'],
'menzies-aviation':['Menzies Aviation conference room with U-shaped tables and an ultra-wide display','Menzies Aviation conference room with ultra-wide display on a navy panelled wall','Small Menzies Aviation meeting room with a round table and wall display','Menzies Aviation huddle room with a round table, wall display and touch panel','Menzies Aviation meeting room with red chairs, wall display and branded artwork','Menzies Aviation executive office with an ultra-wide display on a terracotta wall','Room booking panel outside a Menzies Aviation meeting room'],
'mfb-solicitors':['MFB Solicitors meeting room at Fishmongers’ Hall with a display and leather chairs','MFB Solicitors meeting room with a display on a floor stand and a grey table','MFB Solicitors meeting room with display, ceiling camera and tan chairs','MFB Solicitors meeting room with a wall display and long table','Small MFB Solicitors meeting room with a wall display and grey table']}
# Card subtitles: live card copy for the 6 live projects; CSV summary otherwise
CARD={'carwow-hq':'Complete AV Installation · Event Space Technology','vr-capital':'Audio visual design and installation across meeting rooms and boardrooms','garden-court-chambers':'Meeting Room AV · Open Space Audio visual solution','venner':'AV install · Crestron','wild':'Meeting Room AV Install · Event Space Solution','gridworks':'Full AV Installation · Support','preston-turnbull':'Microsoft Teams Rooms · Interactive displays · Room booking','menzies-aviation':'Microsoft Teams Rooms · 3 meeting rooms & 2 offices','mfb-solicitors':'Video conferencing · Divisible event space · Listed building'}
# Filter tags (derived from each project's own scope text)
TAGS={'carwow-hq':'meeting events','vr-capital':'meeting zoom','garden-court-chambers':'meeting legal','venner':'meeting','wild':'meeting events','gridworks':'meeting support','preston-turnbull':'meeting teams legal','menzies-aviation':'meeting teams','mfb-solicitors':'meeting teams events legal'}
EYEBROW={'carwow-hq':'Technology · Headquarters','vr-capital':'Financial services','garden-court-chambers':'Legal · Chambers','venner':'Professional services','wild':'Event space','gridworks':'Meeting rooms','preston-turnbull':'Legal & advisory','menzies-aviation':'Aviation · Heathrow','mfb-solicitors':'Legal · Grade II listed'}
LOGO={'carwow-hq':'carwow','garden-court-chambers':'garden-court-north-chambers','venner':'venner-shipley','wild':'wild','preston-turnbull':'preston-turnbull'}
for r in P:
    if r['slug']=='menzies-aviation': r['location']='Heathrow, London'  # street address/postcode unconfirmed in source
    r['gal']=sorted(glob.glob(f"assets/projects/{r['slug']}/g*.jpg"),key=lambda x:int(re.findall(r'g(\d+)',x)[-1]))
def orient(f):
    w,h=Image.open(f).size; return 'tall' if h>w*1.1 else ''

def gallery_plan(gal):
    """Lay a gallery out in gap-free rows of a 2-column grid. Returns [(index, figure class)].
    Rows: two landscapes; two portraits ('tall'); a lone portrait spanning two rows beside two stacked
    landscapes ('tall stack'); a lone portrait + lone landscape squared off together ('sq'); a lone
    landscape across the full row ('wide'). Rows keep the original photo order as far as possible."""
    T=[j for j,g in enumerate(gal) if orient(g)=='tall']; L=[j for j in range(len(gal)) if j not in T]
    rows=[]
    while len(T)>=2: rows.append([(T.pop(0),'tall'),(T.pop(0),'tall')])
    if T:
        t=T.pop()
        if len(L)>=2:
            after=[j for j in L if j>t]; pick=(after+[j for j in reversed(L) if j<t])[:2]; pick.sort()
            for j in pick: L.remove(j)
            rows.append([(t,'tall stack')]+[(j,'') for j in pick])
        elif L: rows.append([(L.pop(0),'sq'),(t,'sq tall')])
        else: rows.append([(t,'tall solo')])
    while len(L)>=2: rows.append([(L.pop(0),''),(L.pop(0),'')])
    if L: rows.append([(L.pop(0),'wide')])
    rows.sort(key=lambda row:min(j for j,_ in row))
    return [x for row in rows for x in row]

def last_row_cls(i,k):
    """No-JS default for the projects grid's last row (site.js recomputes after filtering)."""
    c=[]
    if k%3==1 and i==k-1: c.append('r3-1')
    if k%3==2 and i>=k-2: c.append('r3-2')
    if k%2==1 and i==k-1: c.append('r2-1')
    return ' '.join(c)

def pcard(r, cls=''):
    s=r['slug']
    sz='(min-width:1680px) 1520px, 92vw' if 'pfeature' in cls else '(max-width:600px) 92vw, (max-width:960px) 46vw, 31vw'
    return f'''<a class="pcard reveal {cls}" href="/projects/{s}/" data-cat="{TAGS[s]}">
{pic(f"/assets/projects/{s}/card.jpg",ALT[s][0],sz)}
<div class="cap"><span class="meta">{EYEBROW[s]}</span><h3>{r['title']}</h3><p>{CARD[s]}</p><span class="go">View project →</span></div></a>'''

SECTOR={
 'carwow-hq':'Technology','vr-capital':'Financial services','garden-court-chambers':'Legal',
 'venner':'Professional services','wild':'Event space','gridworks':'Workplace technology',
 'preston-turnbull':'Legal & advisory','menzies-aviation':'Aviation','mfb-solicitors':'Legal'
}
SIZE={
 'menzies-aviation':'3 meeting rooms and 2 offices',
 'mfb-solicitors':'4 video conferencing rooms and a divisible event space'
}
for r in P:
    r['gal']=sorted(glob.glob(f"assets/projects/{r['slug']}/g*.jpg"),key=lambda x:int(re.findall(r'g(\d+)',x)[-1]))

QUOTES=[("The BMT solution has significantly improved our team’s productivity. The integration was seamless and has already had a positive impact on our operations.","Billy White","Events Manager, Preston Turnbull"),
("It has transformed meeting participation from a routine task into an engaging experience that users actively seek out.","Noel V. Pereira","Operational Standards Manager – Cargo, Menzies Aviation"),
("The AV solution BMT delivered has vastly improved productivity and allowed users to quickly set up Teams calls without IT assistance. I strongly recommend BMT to other law firms or any company looking to enhance its AV equipment, especially if you operate in a listed environment.","Paul Whitting","Telecommunications and Office Facilities, MFB Solicitors"),
("The quality of BMT’s service and response has been excellent since the introduction of the equipment, and my initial impression of the solution and delivery was very good.","Paul Whitting","MFB Solicitors"),
("Often, I struggle to understand any kind of tech explanation, but Jack was clear and concise, making complex concepts accessible.","Joel George","Paralegal, MFB Solicitors"),
("I am really happy with the training session. I now have a complete understanding of how to use the video conferencing systems.","Maksym Gorianskyi","Paralegal, MFB Solicitors"),
("Impressively, BMT managed to install and activate a dedicated fibre line within just one week.","Paul Bohannon","London Forfaiting Company"),
("They were able to deliver on a very tight timeline and, somewhat amazingly, everything worked the first time we tried to use it.","Kevin Leicht","Index Exchange"),
("We have internet up and running thanks to your great team … Ben and Jack were amazing.","Ian Cooke","Keystone Law")]
import mkt_site
pages, pages_404 = mkt_site.build(globals())

def stub(path, target):
    """Tiny redirect page at <path> pointing at clean URL <target> (root-absolute)."""
    d=os.path.dirname(path)
    if d: os.makedirs(d,exist_ok=True)
    open(path,'w',encoding='utf-8').write(f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>Redirecting…</title>
<link rel="canonical" href="{SITE}{target}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}"+location.hash)</script></head><body><p><a href="{target}">Continue to Business Movers Technology</a></p></body></html>''')

for f in glob.glob('*.html'): os.remove(f)
for d in glob.glob('projects/coming-soon-*'):
    shutil.rmtree(d)

# Google Search Console verification file (must stay)
open('google1286ff5e57f0c72b.html','w').write('google-site-verification: google1286ff5e57f0c72b.html')
for n,s in pages.items():
    out=URL[n].strip('/'); out=(out+'/' if out else '')+'index.html'
    if os.path.dirname(out): os.makedirs(os.path.dirname(out),exist_ok=True)
    open(out,'w',encoding='utf-8').write(s)
open('404.html','w',encoding='utf-8').write(pages_404)
# ---------- old .html URLs -> clean URLs (redirect stubs so existing links keep working)
for n in pages:
    if n!='index': stub(f'{n}.html',URL[n])
# ---------- old Wix URLs -> clean URLs (static redirect stubs)
OLD={'home':'/','about-9':'/about-us/','team-3':'/about-us/','copy-of-about-us':'/services/','copy-of-services':'/projects/',
 'copy-of-projects':'/contact/','copy-of-projects-1':purl('carwow-hq'),'inquiry-services-page':'/contact/','book-online':'/contact/',
 'service-page/av-demo-with-multi-camera-solutions':'/contact/','service-page/corporate-seminar':'/contact/','service-page/online-meeting':'/contact/'}
for old,new in OLD.items(): stub(f'{old}/index.html',new)
# ---------- favicons: white BMT logo on a navy square (as the old 64px favicon), at 48px multiples + apple-touch-icon + /favicon.ico
def square_icon(n, pad=.14):
    im=Image.new('RGBA',(n,n),(10,42,94,255)); lg=Image.open('assets/img/bmt-logo-white.png').convert('RGBA')
    w=round(n*(1-2*pad)); lg=lg.resize((w,round(lg.height*w/lg.width)),Image.LANCZOS)
    im.alpha_composite(lg,((n-lg.width)//2,(n-lg.height)//2)); return im
for n in (48,96,144,192,512): square_icon(n).save(f'assets/img/icon-{n}.png',optimize=True)
square_icon(180,.12).convert('RGB').save('apple-touch-icon.png',optimize=True)
square_icon(48).save('favicon.ico',sizes=[(16,16),(32,32),(48,48)])
# ---------- sitemap + robots
# lastmod = the date the page's content (title, meta description, visible text in <main>) last changed, taken from git
# history, or today if this build changes it. CSS/JS/markup-only changes don't bump it.
def fingerprint(h):
    if '<main' not in h: return None  # redirect stub
    t=re.search(r'<title>(.*?)</title>',h,re.S); d=re.search(r'<meta name="description" content="(.*?)"',h)
    m=h[h.index('<main'):h.index('</main>')] if '</main>' in h else h[h.index('<main'):]
    txt=' '.join(html.unescape(re.sub(r'<[^>]+>',' ',m)).split())
    return hashlib.sha1('|'.join([t.group(1) if t else '',html.unescape(d.group(1)) if d else '',txt]).encode()).hexdigest()
def git(*a): return subprocess.run(['git',*a],capture_output=True,text=True).stdout
def lastmod(n, out):
    today=datetime.date.today().isoformat()
    paths=[out]+([f'{n}.html'] if n!='index' else [])   # before clean URLs (8c7ba82) pages lived at <name>.html
    hist=[]
    for line in git('log','--reverse','--format=%H %cs','--',*paths).split('\n'):
        if not line: continue
        c,day=line.split()
        for pth in paths:
            fp=fingerprint(git('show',f'{c}:{pth}'))
            if fp: hist.append((day,fp)); break
    date,prev=None,None
    for day,fp in hist:
        if fp!=prev: date,prev=day,fp
    return date if date and prev==fingerprint(pages[n]) else today
urls=[(URL[n],lastmod(n,(URL[n].strip('/')+'/' if URL[n]!='/' else '')+'index.html')) for n in pages]
open('sitemap.xml','w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n' for u,d in urls)+'</urlset>\n')
open('robots.txt','w',encoding='utf-8').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
print('built',len(pages),'pages + 404,',len(pages)-1,'.html redirects,',len(OLD),'Wix redirects')
