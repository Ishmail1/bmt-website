# Static site generator for the BMT coded preview. Run: python3 build.py
import csv, re, html, os, glob, json, hashlib, subprocess, datetime, shutil
from PIL import Image
V='chris5'  # cache-bust tag for style.css / site.js (preview redesign)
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

def cb(label):
    """Visible preview placeholder. Never invent CB copy as fact."""
    return f'<span class="cb-ph">[CB to supply: {html.escape(label)}]</span>'

def vis(s, label):
    """Show existing published text; surface [PLACEHOLDER]/[CONFIRM] markers instead of stripping them."""
    s=(s or '').strip()
    if not s or s.startswith('[PLACEHOLDER'):
        return cb(label)
    def repl_mark(m):
        raw=m.group(0)[1:-1]
        kind,_,rest=raw.partition(':')
        rest=(rest or '').strip()
        if kind.upper().startswith('CONFIRM'):
            return f'<span class="cb-ph">[CB to confirm: {html.escape(rest or label)}]</span>'
        return cb(rest or label)
    return re.sub(r'\[(?:PLACEHOLDER|CONFIRM)[^\]]*\]', repl_mark, s)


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
    s=r['slug']; img=r.get('img_slug',s)
    phish=' is-ph' if r.get('placeholder') else ''
    badge='<span class="ph-badge">Placeholder — [CB to supply]</span>' if r.get('placeholder') else ''
    sz='(min-width:1680px) 1520px, 92vw' if 'pfeature' in cls else '(max-width:600px) 92vw, (max-width:960px) 46vw, 31vw'
    return f'''<a class="pcard reveal {cls}{phish}" href="/projects/{s}/" data-cat="{TAGS[s]}">
{pic(f"/assets/projects/{img}/card.jpg",ALT[s][0],sz)}
<div class="cap">{badge}<span class="meta">{EYEBROW[s]}</span><h3>{r['title']}</h3><p>{CARD[s]}</p><span class="go">View project →</span></div></a>'''

# 21 clearly marked placeholder slots so the Projects index totals 30.
# Reuse existing photos (no invented clients). Pages stay distinct via slug + CB labels.
REAL_P=list(P)
SRC_SLUGS=[r['slug'] for r in REAL_P]
SECTOR={
 'carwow-hq':'Technology','vr-capital':'Financial services','garden-court-chambers':'Legal',
 'venner':'Professional services','wild':'Event space','gridworks':'Workplace technology',
 'preston-turnbull':'Legal & advisory','menzies-aviation':'Aviation','mfb-solicitors':'Legal'
}
SIZE={
 'menzies-aviation':'3 meeting rooms and 2 offices',
 'mfb-solicitors':'4 video conferencing rooms and a divisible event space'
}
for i in range(1, 22):
    src=SRC_SLUGS[(i-1)%len(SRC_SLUGS)]
    n=f'{i:02d}'; slug=f'coming-soon-{n}'
    title=f'Coming soon {n}'
    P.append({'title':title,'slug':slug,'location':'','type':'','duration':'','summary':'','challenge':'','solution':'','result':'','quote':'','quoteAuthor':'','placeholder':True,'img_slug':src,'order':str(100+i)})
    SEO[slug]=(f'Coming soon {n} | BMT Projects','Placeholder project slot awaiting content from CB.')
    ALT[slug]=[f'Placeholder photograph (reused from another BMT project) for coming soon slot {n}']+ALT[src][1:]
    CARD[slug]='[CB to supply: project summary]'
    TAGS[slug]='coming'
    EYEBROW[slug]='Placeholder'
for r in P:
    r['gal']=sorted(glob.glob(f"assets/projects/{r.get('img_slug', r['slug'])}/g*.jpg"),key=lambda x:int(re.findall(r'g(\d+)',x)[-1]))

POTM=f'''<section class="potm" id="product-of-the-month"><div class="container potm-grid reveal">
<div><span class="eyebrow">This month</span><h2>Product of the month</h2>
<p>{cb('product name')}</p>
<p>{cb('short description and why it is being promoted this month')}</p>
<p>{cb('key specification or offer details')}</p>
<div class="ctas" style="margin-top:1.25rem"><a class="btn btn-blue" href="/contact/#contact-form">Ask about this product</a></div></div>
<div>{pic('/assets/img/service-acoustic-treatments.jpg','Placeholder image for product of the month — existing site photograph until CB supplies a product image','(max-width:860px) 92vw, 46vw')}</div>
</div></section>'''

pages={}
# ---------- HOME
logos=[('carwow','Carwow'),('garden-court-north-chambers','Garden Court North Chambers'),('preston-turnbull','Preston Turnbull'),('venner-shipley','Venner Shipley'),('wild','Wild')]
# Official sites only; Wild has no confirmed public URL, so its logo is not linked.
LOGO_SITES={'carwow':'https://www.carwow.co.uk','garden-court-north-chambers':'https://www.gcnchambers.co.uk','preston-turnbull':'https://www.preston-turnbull.com','venner-shipley':'https://www.vennershipley.co.uk'}
def logo_item(f,a):
    img=icon(f'/assets/logos/{f}.png',f'{a} logo',px=154)
    url=LOGO_SITES.get(f)
    return f'<a href="{url}" target="_blank" rel="noopener">{img}</a>' if url else f'<span>{img}</span>'
LOGO_TRACK=''.join(logo_item(f,a) for f,a in logos)
PRODUCTS=[
 ('fibre','Fibre / Wayleave Management','/services/#digital-infrastructure','p-fibre','Fibre connectivity and wayleave management for workplace moves and upgrades. '+cb('short example')),
 ('meeting','Meeting Room','/services/#audio-visual','p-meeting','Meeting rooms designed, installed and supported so they are ready to use on day one. '+cb('short example')),
 ('acoustics','Acoustics','/services/#meeting-space','p-acoustics','Acoustic treatment, pods and booths that make meeting spaces comfortable and usable. '+cb('short example')),
 ('it','IT Support','/services/#it-support','p-it','IT support covering break-fix, delivery and cyber security for your workplace. '+cb('short example')),
]
STEPS=[('Survey','We start on site, or from the plans if the walls aren\'t built yet, to understand your spaces, people and goals.'),
 ('Design','We design consistent, easy-to-use rooms and resilient connectivity, choosing the right platform and products for how you work.'),
 ('Install','Our engineers install, test and project-manage the work around your programme, so you\'re live and ready on completion day.'),
 ('Support','Training at handover, then ongoing support: remote help, onsite engineering, firmware and security updates, and warranty management.')]
QUOTES=[("The BMT solution has significantly improved our team’s productivity. The integration was seamless and has already had a positive impact on our operations.","Billy White","Events Manager, Preston Turnbull"),
("It has transformed meeting participation from a routine task into an engaging experience that users actively seek out.","Noel V. Pereira","Operational Standards Manager – Cargo, Menzies Aviation"),
("The AV solution BMT delivered has vastly improved productivity and allowed users to quickly set up Teams calls without IT assistance. I strongly recommend BMT to other law firms or any company looking to enhance its AV equipment, especially if you operate in a listed environment.","Paul Whitting","Telecommunications and Office Facilities, MFB Solicitors"),
("The quality of BMT’s service and response has been excellent since the introduction of the equipment, and my initial impression of the solution and delivery was very good.","Paul Whitting","MFB Solicitors"),
("Often, I struggle to understand any kind of tech explanation, but Jack was clear and concise, making complex concepts accessible.","Joel George","Paralegal, MFB Solicitors"),
("I am really happy with the training session. I now have a complete understanding of how to use the video conferencing systems.","Maksym Gorianskyi","Paralegal, MFB Solicitors"),
("Impressively, BMT managed to install and activate a dedicated fibre line within just one week.","Paul Bohannon","London Forfaiting Company"),
("They were able to deliver on a very tight timeline and, somewhat amazingly, everything worked the first time we tried to use it.","Kevin Leicht","Index Exchange"),
("We have internet up and running thanks to your great team … Ben and Jack were amazing.","Ian Cooke","Keystone Law")]
HERO_SLIDES=[
 ('/assets/img/home-hero.jpg','Long boardroom table with blue chairs facing a wall-mounted display at Carwow’s London HQ'),
 ('/assets/img/projects-hero.jpg','Workplace meeting space photograph — placeholder hero image until CB supplies three hero pictures'),
 ('/assets/img/about-photo.jpg','Boardroom with an oval timber table, video display and striped artwork on the walls — placeholder hero image until CB supplies three hero pictures'),
]
hero_slides=''.join(f'<div class="hero-slide{" is-on" if i==0 else ""}"><div class="hero-bg">{pic(src,alt,lazy=i>0,high=i==0)}</div></div>' for i,(src,alt) in enumerate(HERO_SLIDES))
hero_dots=''.join(f'<button type="button" class="hero-dot" aria-label="Show hero image {i+1}" aria-current="{"true" if i==0 else "false"}"><i></i></button>' for i in range(len(HERO_SLIDES)))
pages['index']=head('Business Movers Technology | Workplace Tech London','Fibre, IT support, audio visual and acoustics for London workplaces. BMT designs, installs and supports technology that keeps your business moving.',path='/',ld=[WEBSITE])+header('/')+f'''
<main>
<section class="hero hero-slider" aria-label="Featured photographs">
<div class="hero-slides">{hero_slides}</div>
<div class="container">
<p class="hero-kicker">Business Movers Technology</p>
<h1 class="hero-slogan">{cb('slogan')}</h1>
<p class="hero-lead">{cb('hero introductory text')}</p>
<p class="cb-note">Hero photographs: existing site images used until CB supplies three pictures (due 2 Dec).</p>
<div class="ctas"><a class="btn btn-blue" href="/contact/">Book a Consultation</a><a class="btn btn-outline" href="/projects/">View Our Projects</a></div></div>
<div class="hero-dots" role="group" aria-label="Hero photographs">{hero_dots}</div>
<a class="scroll-down" href="#overview" aria-label="Scroll down"></a></section>

<section id="overview"><div class="container reveal">
<span class="eyebrow">What we do</span>
<h2 style="margin-top:8px">A high-level overview</h2>
<hr class="rule">
<p class="overview-copy">{cb('homepage overview / what we do')}</p>
<p class="overview-copy">{cb('supporting paragraph on how BMT works with clients')}</p>
</div></section>

<section id="clients" class="clients center" style="padding-block:clamp(48px,6vw,80px)"><div class="container reveal">
<h2>Trusted by organisations</h2>
<p>Supporting landlords, occupiers and project teams with workplace technology from concept through to ongoing support.</p>
<div class="logo-marquee" aria-label="Organisations BMT has worked with">
<div class="logo-track">{LOGO_TRACK}{LOGO_TRACK}</div>
</div>
</div></section>

<section id="products"><div class="container">
<div class="center reveal"><span class="eyebrow">Main products</span><h2 style="margin-top:8px">What we deliver</h2><hr class="rule"></div>
<div class="products">{''.join(f'<a class="product {cls} reveal" href="{href}"><h3>{t}</h3><p>{d}</p><span class="link">Learn more →</span></a>' for key,t,href,cls,d in PRODUCTS)}</div>
<p class="center" style="margin-top:36px"><a class="btn btn-navy" href="/services/">All services →</a></p>
</div></section>

<section class="bg-grey" id="projects-highlight"><div class="container">
<div class="sec-head"><div><span class="eyebrow">Our work</span><h2 style="margin-top:8px">Projects</h2>
<p style="color:var(--muted);max-width:620px;margin-top:10px">Every project below is a working environment we designed, installed and now support. Further case studies are marked as placeholders on the projects page.</p></div>
<div style="display:flex;gap:18px;align-items:center"><a class="link" href="/projects/">View all projects →</a><div class="arrows"><button class="arrow" data-prev aria-label="Previous projects">←</button><button class="arrow" data-next aria-label="Next projects">→</button></div></div></div>
<div class="carousel"><div class="track">{''.join(f'<a class="slide" href="/projects/{r["slug"]}/">{pic(f"/assets/projects/{r["slug"]}/card.jpg",ALT[r["slug"]][0],"(max-width:600px) 78vw, (max-width:960px) 45vw, 30vw")}<div class="cap"><h3>{r["title"]}</h3><p>{CARD[r["slug"]]}</p></div></a>' for r in REAL_P)}</div></div>
</div></section>

<section id="slas"><div class="container reveal">
<span class="eyebrow">Support</span>
<h2 style="margin-top:8px">Response times and SLAs</h2>
<p class="overview-copy">Published figures will be supplied by CB. The labels below are structure only — these are not live commitments.</p>
<div class="sla-grid">
<div class="sla"><p class="fig">{cb('priority response time')}</p><p>Priority / critical incidents</p></div>
<div class="sla"><p class="fig">{cb('standard response time')}</p><p>Standard support requests</p></div>
<div class="sla"><p class="fig">{cb('availability or other SLA figure')}</p><p>Service availability</p></div>
</div>
</div></section>

<section class="bg-grey" id="room-builder-teaser"><div class="container rb-teaser">
<div class="reveal"><span class="eyebrow">Room Builder</span><h2 style="margin-top:8px">Design a meeting room</h2>
<p class="overview-copy">Start with a pre-made package, or speak to BMT to fully design a space around how you work.</p>
<p class="overview-copy">{cb('short Room Builder teaser copy')}</p>
<div class="ctas" style="margin-top:1.25rem"><a class="btn btn-blue" href="/room-builder/">Open Room Builder</a><a class="btn btn-navy" href="/contact/#contact-form">Speak to BMT to fully design</a></div></div>
<div class="reveal">{pic('/assets/img/services-hero.jpg','Conference room with a wide display — Room Builder teaser photograph','(max-width:860px) 92vw, 46vw')}</div>
</div></section>

<section><div class="container">
<div class="reveal"><span class="eyebrow">Our process</span><h2 style="margin-top:8px">How we work</h2><p style="color:var(--muted);margin-top:10px">One partner from first conversation to day-one go-live and beyond.</p></div>
<div class="steps">{''.join(f'<div class="step reveal"><b>{i:02d}</b><h3>{t}</h3><p>{d}</p></div>' for i,(t,d) in enumerate(STEPS,1))}</div>
</div></section>

<section class="bg-grey" id="testimonials"><div class="container">
<div class="center reveal"><span class="eyebrow">Testimonials</span><h2 style="margin-top:8px">What our clients say</h2><hr class="rule">
<p style="color:var(--muted)">Quotes already published on the current site. Additional testimonials: {cb('further client quotes')}.</p></div>
<div class="quotes">{''.join(f'<figure class="qcard reveal"><p>{q}</p><cite><b>{n}</b>{r}</cite></figure>' for q,n,r in QUOTES)}</div>
</div></section>

{POTM}
{CTA}
</main>'''+FOOTER

# ---------- ABOUT
wwd=[('microsoft-teams-zoom-meeting-rooms','Microsoft Teams and Zoom meeting rooms'),('it-support-managed-services','IT Support &amp; Managed Services'),
 ('audio-visual-solutions','Audio Visual Solutions'),('cctv-access-control','CCTV &amp; Access Control'),
 ('enterprise-internet-connectivity','Enterprise Internet Connectivity'),('digital-signage','Digital Signage'),
 ('structured-cabling-network-infrastructure','Structured Cabling &amp; Network Infrastructure'),('room-booking-workplace-technology','Room Booking &amp; Workplace Technology'),
 ('wifi-design-heatmapping','Wi-Fi Design &amp; Heatmapping'),('acoustic-solutions-sound-management','Acoustic Solutions &amp; Sound Management')]
pages['about']=head('About BMT | Business Movers Technology','One trusted partner for workplace technology – consultancy, design, installation, project management, training and ongoing support.','assets/img/about-photo.jpg',path='/about-us/',ld=[crumbs(('About Us','/about-us/'))])+header('/about-us/')+page_hero('About Us','about-photo.jpg','Smarter, better-connected workplaces.')+f'''
<main>
<section><div class="container split">
<div class="reveal"><span class="eyebrow">Who we are</span><h2 style="margin-top:8px">About Business Movers Technology</h2><hr class="rule">
<p class="about-placeholder">{cb('About Us opening paragraph')}</p>
<p class="about-placeholder">{cb('About Us story / how BMT works with clients')}</p>
<p class="about-placeholder">{cb('About Us closing paragraph')}</p>
<p class="cb-note">Chris is rewriting this page. Existing published copy has been taken down on this preview only, ready for CB content (due 2 Dec).</p>
</div>
<div class="photo reveal">{pic('/assets/img/about-photo.jpg','Boardroom with an oval timber table, video display and striped artwork on the walls','(max-width:860px) 92vw, 46vw')}</div>
</div></section>

<section class="bg-grey"><div class="container reveal">
<h2>Our location</h2>
<p>We are based at <strong>1st Floor, 1 Bastwick Street, London, EC1V 3NU</strong>.</p>
<p style="color:var(--muted);max-width:40rem">The EC1V 3PS postcode sometimes associated with Bastwick Street belongs to a different building (47–58 Bastwick Street). The office address used across this site is EC1V 3NU.</p>
<p style="margin-top:12px"><a class="link" href="https://www.google.com/maps/search/?api=1&amp;query=1+Bastwick+Street+London+EC1V+3NU" target="_blank" rel="noopener">Open in Google Maps →</a></p>
</div></section>

<section><div class="container">
<div class="center reveal"><h2>What we do</h2><hr class="rule"><p style="color:var(--muted)">We bring together the technologies that modern businesses need, including:</p></div>
<ul class="whatwedo reveal" style="margin:28px auto 0">{''.join(f'<li>{icon(f"/assets/icons/{i}.png",px=48)}<span>{t}</span></li>' for i,t in wwd)}</ul>
</div></section>

<section class="bg-grey" id="ask-human"><div class="container ask-human-inline reveal">
<span class="eyebrow">Talk to us</span>
<h2 style="margin-top:8px">Ask for a human</h2>
<p>If you would rather speak to someone in the team than use a form, call us or send a message and ask for a person. There is also a “Talk to a human” button on every page.</p>
<div class="ctas" style="margin-top:1.25rem"><a class="btn btn-blue" href="/contact/#contact-form">Send a message</a><a class="btn btn-navy" href="{TEL}">Call {PHONE}</a></div>
</div></section>

<section><div class="container">
<div class="center reveal"><span class="eyebrow">Client voices</span><h2 style="margin-top:8px">What our clients say</h2><hr class="rule"></div>
<div class="quotes">{''.join(f'<figure class="qcard reveal"><p>{q}</p><cite><b>{n}</b>{r}</cite></figure>' for q,n,r in QUOTES)}</div>
</div></section>
{CTA}
</main>'''+FOOTER

# ---------- SERVICES
AVREL=['carwow-hq','vr-capital','menzies-aviation','mfb-solicitors','preston-turnbull','garden-court-chambers','venner','wild','gridworks']
TITLES={r['slug']:r['title'] for r in P if not r.get('placeholder')}
def rel(slugs): return ''.join(f'<a href="/projects/{s}/">{TITLES[s]}</a>' for s in slugs)
SROWS=[
('digital-infrastructure','Digital Infrastructure','feature-connectivity.png','service-telecoms-photo.jpg','Blue network cables connected to a patch panel','svc-infra',
 'Fibre, Wi-Fi and consultancy for workplaces that need to stay connected through a move, a fit-out or an upgrade.',
 ['Fibre / wayleave management — we install new fibre, manage the wayleave and liaise with Openreach','Wi-Fi design, desktop and onsite surveys, LANs, VLANs and firewalls','Consultancy for connectivity, resilience and dual-circuit failover','Fibre internet from 100Mbps to 10Gbps, fully managed, with 24/7 support'],
 '',''),
('it-support','IT Support','feature-it-support.jpg','service-it-support.jpg','Engineer working inside a computer','svc-it',
 'IT support that covers break-fix, delivery and cyber security, with responsive technical help when you need it.',
 ['Break-fix and responsive technical support, remote and onsite','Delivery of managed IT services for day-to-day workplace operations','Cyber security, firmware and security updates, and warranty management','Infrastructure that connects everything from staff PCs to the door entry system'],
 rel(['gridworks']),''),
('audio-visual','Audio Visual','feature-audio-visual.jpg','services-hero.jpg','Menzies Aviation conference room with U-shaped tables and an ultra-wide display','svc-av',
 'Meeting rooms, event spaces and AV consultancy, from two-person huddle rooms to 100+ person events, integrated with Microsoft Teams or Zoom Rooms.',
 ['Meeting rooms — Microsoft Teams Rooms and Zoom Rooms with one-touch join','Event space technology for presentations, training and divisible rooms','Consultancy for room design, control systems and consistent user experience','Digital signage, wayfinding, and room and desk booking'],
 rel(AVREL),''),
('meeting-space','Meeting Space','feature-meeting-spaces.jpg','service-acoustic-treatments.jpg','Dark acoustic fabric texture','svc-space',
 'Acoustics, pods and booths designed so people can meet, call and concentrate comfortably.',
 ['Acoustics — treatments and sound management for meeting rooms and open spaces','Pods for focused work and private calls','Booths and collaborative workplace environments','Considered at design stage alongside your AV, not as an afterthought'],
 '','')
]
pages['services']=head('Services | Digital Infrastructure, IT, AV & Meeting Space | BMT','Digital infrastructure, IT support, audio visual and meeting space services for modern offices — fully project-managed and supported by BMT.','assets/img/services-hero.jpg',path='/services/',ld=[crumbs(('Services','/services/'))])+header('/services/')+page_hero('Services','services-hero.jpg','Specialist solutions in digital infrastructure, IT support, audio visual and meeting space, designed for modern workplaces.')+f'''
<main><section style="padding-block:40px"><div class="container">
<p class="center" style="font-weight:600;margin-bottom:18px">All services come with full project management, consultancy and support.</p>
<nav class="snav" aria-label="Services">{''.join(f'<a href="#{a}">{icon(f"/assets/icons/{i}",px=32)}{t}</a>' for a,t,i,*_ in SROWS)}</nav></div></section>
{''.join(f'''<section class="svc-band {cls}{' flip' if i%2 else ''}" id="{a}"><div class="container">
<div class="copy reveal">{icon("/assets/icons/"+ic,cls="sicon",px=56)}<h2>{t}</h2><p>{body}</p><ul>{''.join(f'<li>{b}</li>' for b in bl)}</ul>
{f'<div class="related"><strong>Related projects</strong>{rl}</div>' if rl else ''}
<a class="btn btn-navy" href="/contact/">Discuss your project →</a></div>
<div class="reveal">{pic("/assets/img/"+img,alt,"(max-width:860px) 92vw, 46vw")}</div>
</div></section>''' for i,(a,t,ic,img,alt,cls,body,bl,rl,note) in enumerate(SROWS))}
{CTA}</main>'''+FOOTER

# ---------- PROJECTS index
chips=[('all','All projects'),('meeting','Meeting rooms &amp; boardrooms'),('events','Event spaces'),('teams','Microsoft Teams Rooms'),('zoom','Zoom Rooms'),('legal','Legal'),('support','Ongoing support'),('coming','Coming soon — [CB to supply]')]
feat=P[0]
pages['projects']=head('Projects | Workplace AV & Technology | BMT','See the boardrooms, meeting rooms and event spaces BMT has designed, installed and supports for clients across London.','assets/img/projects-hero.jpg',path='/projects/',ld=[crumbs(('Projects','/projects/'))])+header('/projects/')+page_hero('Projects','projects-hero.jpg')+f'''
<main><section><div class="container">
<p class="intro-line reveal">Nine documented projects are shown first, with 21 clearly marked placeholder slots so this page totals 30 — as requested while further case studies are supplied by CB.</p>
<div class="chips" role="group" aria-label="Filter projects">{''.join(f'<button class="chip{" active" if k=="all" else ""}" data-filter="{k}" aria-pressed="{"true" if k=="all" else "false"}">{t.upper()}</button>' for k,t in chips)}</div>
<p class="count" id="pcount" aria-live="polite">{len(P)} projects</p>
<h2 class="sr-only">All projects</h2>
<div class="pgrid three">{pcard(feat,'pfeature')}{''.join(pcard(r,last_row_cls(i,len(P)-1)) for i,r in enumerate(P[1:]))}</div>
</div></section>
{CTA}</main>'''+FOOTER

# Project -> service contextual links (every documented project is an AV install; Gridworks also has ongoing support)
PSVC={s:[('audio-visual','Audio Visual')] for s in TITLES}
PSVC['gridworks']=[('audio-visual','Audio Visual'),('it-support','IT Support')]
def svc_fact(s):
    if s not in PSVC: return ''
    return f'<div><dt>Services</dt><dd>{" · ".join(f"<a class={chr(34)}svc-link{chr(34)} href={chr(34)}/services/#{a}{chr(34)}>{t}</a>" for a,t in PSVC[s])}</dd></div>'

FEEDBACK={
 'preston-turnbull':[QUOTES[0]],
 'menzies-aviation':[QUOTES[1]],
 'mfb-solicitors':[QUOTES[2],QUOTES[3],QUOTES[4]],
}
def feedback_html(slug):
    items=list(FEEDBACK.get(slug,[]))
    cards=''
    for i in range(3):
        if i<len(items):
            q,n,role=items[i]
            cards+=f'<figure class="qcard reveal"><p>{q}</p><cite><b>{n}</b>{role}</cite></figure>'
        else:
            cards+=f'<figure class="qcard reveal"><p>{cb("client quote "+str(i+1))}</p><cite>{cb("name, role and organisation")}</cite></figure>'
    return f'<section class="bg-grey" id="the-feedback"><div class="container"><div class="reveal"><h2>The feedback</h2><p class="cb-note">Only quotes already published on the current site are shown as fact. Empty slots are waiting for CB.</p></div><div class="feedback">{cards}</div></div></section>'

# ---------- PROJECT pages
for i,r in enumerate(P):
    s=r['slug']; img=r.get('img_slug',s); nxt=P[(i+1)%len(P)]; nxt_img=nxt.get('img_slug',nxt['slug']); alts=ALT[s]
    gal=r['gal']; figs=''
    for j,cls in gallery_plan(gal):
        g=gal[j]
        gs='(min-width:1680px) 1520px, 92vw' if 'wide' in cls else '(max-width:600px) 92vw, (min-width:1680px) 760px, 46vw'
        figs+=f'<figure class="reveal {cls}">{pic("/"+g,alts[j+1] if j+1<len(alts) else r["title"],gs,attrs=f" data-full={chr(34)}/{g}{chr(34)}")}</figure>'
    client = cb('client') if r.get('placeholder') else r['title']
    sector = cb('sector') if r.get('placeholder') else SECTOR.get(s) or cb('sector')
    typ = vis(r.get('type'),'type (for example AV or fibre install)')
    loc = vis(r.get('location'),'location')
    size = SIZE.get(s) or cb('size')
    facts=''.join(f'<div{c}><dt>{k}</dt><dd>{v}</dd></div>' for k,v,c in [
        ('Location',loc,' class="loc"'),
        ('Client',client,''),
        ('Sector',sector,''),
        ('Type',typ,''),
        ('Size',size,''),
    ])+svc_fact(s)
    if r.get('placeholder'):
        project_html=f'<section id="the-project"><div class="container reveal"><h2>The project</h2><p>{cb("high-level project description")}</p></div></section>'
        badge='<p class="proj-badge">Placeholder project — [CB to supply]</p>'
        summary=cb('short project introduction')
        title_show=f'{r["title"]} — {cb("project title")}'
    else:
        paras=[vis(r.get('summary'),'high-level project description')]
        for f,lab in [('challenge','the brief'),('solution','what we delivered'),('result','the result')]:
            if (r.get(f) or '').strip():
                paras.append(vis(r[f],lab))
        project_html=f'<section id="the-project"><div class="container reveal"><h2>The project</h2>{"".join(f"<p>{p}</p>" for p in paras)}</div></section>'
        badge=''
        summary=vis(r.get('summary'),'short project introduction')
        title_show=r['title']
    gallery_html=f'<section class="gallery-wrap" style="padding-top:0"><div class="gallery gallery-fw">{figs}</div></section>' if figs else ''
    t,d=SEO[s]
    URL[f'project-{s}']=purl(s); pages[f'project-{s}']=head(t,d,f'assets/projects/{img}/hero.jpg',path=purl(s),ld=[crumbs(('Projects','/projects/'),(r['title'],purl(s)))])+header('/projects/').replace('href="/projects/">','href="/projects/" aria-current="page">',1)+f'''
<main>
<section class="proj-hero">{pic(f"/assets/projects/{img}/hero.jpg",alts[0],cls="bg",high=True)}<div class="container">
<p class="crumbs"><a href="/projects/">Projects</a> · {EYEBROW[s]}</p>{badge}<h1>{title_show}</h1>
<p style="max-width:640px;margin-top:16px;opacity:.92">{summary}</p></div></section>
<div class="container"><dl class="facts">{facts}</dl></div>
{project_html}
{gallery_html}
{feedback_html(s)}
<a class="nextp" href="/projects/{nxt['slug']}/">{pic(f"/assets/projects/{nxt_img}/card.jpg","")}<div><span>Next project</span><strong>{nxt['title']} →</strong></div></a>
<section class="cta-band"><div class="container reveal"><h2>Planning something similar?</h2><p>Talk to our team about your next workplace technology project.</p>
<div class="ctas"><a class="btn btn-blue" href="/contact/">Discuss your project</a><a class="btn btn-outline" href="{TEL}">Call {PHONE}</a></div></div></section>
</main><div class="lightbox" role="dialog" aria-label="Image viewer"><button aria-label="Close">×</button><img alt="" width="1" height="1" src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"></div>'''+FOOTER

# ---------- ROOM BUILDER
RB_PACKS=[
 ('Huddle','2–4 people',['Display and camera package','Simple one-touch join','Compact table setup']),
 ('Meeting room','6–10 people',['Wall or recessed display','Table microphone array','Room booking panel']),
 ('Boardroom','10–16 people',['Large or ultra-wide display','Ceiling or table audio','Presentation and conferencing']),
 ('Event / divisible','16+ people',['Event or divisible space layout','Multiple displays or overflow','Support for presentations and hybrid events']),
]
pages['room-builder']=head('Room Builder | Design a Meeting Room | BMT','Explore pre-made meeting room packages and speak to Business Movers Technology to fully design your space.','assets/img/services-hero.jpg',path='/room-builder/',ld=[crumbs(('Room Builder','/room-builder/'))])+header('/room-builder/')+page_hero('Room Builder','services-hero.jpg','Design a meeting room with BMT.')+f'''
<main>
<section class="rb-hero"><div class="container reveal">
<span class="eyebrow">Room Builder</span>
<h2 style="margin-top:8px">Design a meeting room</h2>
<hr class="rule">
<p>Choose a starting point below, then speak to BMT to fully design the room around how your team meets, presents and collaborates.</p>
<p>{cb('introductory Room Builder copy')}</p>
</div></section>
<section class="bg-grey"><div class="container">
<div class="reveal"><h2>Pre-made packages</h2>
<p style="color:var(--muted);margin-top:8px">Example sizes and options only. Names, contents and pricing will be supplied by CB.</p></div>
<div class="rb-packs">{''.join(f'''<article class="rb-pack reveal"><p class="size">{sz}</p><h3>{name}</h3>
<p>{cb('package name / official title')}</p>
<ul class="bul">{''.join(f'<li>{cb("item: "+item)}</li>' for item in items)}</ul>
<p>{cb('guide price or inclusions')}</p></article>''' for name,sz,items in RB_PACKS)}</div>
</div></section>
<section class="cta-band"><div class="container reveal">
<h2>Speak to BMT to fully design</h2>
<p>Tell us about the room, the number of people and how you meet. We will design the space with you.</p>
<div class="ctas"><a class="btn btn-blue" href="/contact/#contact-form">Speak to BMT to fully design</a><a class="btn btn-outline" href="{TEL}">Call {PHONE}</a></div>
</div></section>
</main>'''+FOOTER

# ---------- CONTACT
pages['contact']=head('Contact BMT | Book a Consultation','Talk to Business Movers Technology about your next workplace technology project. Call 020 3909 8200 or send us a message through our contact form.','assets/img/contact-hero.jpg',path='/contact/',ld=[crumbs(('Contact Us','/contact/'))])+header('/contact/')+page_hero('Contact Us','contact-hero.jpg')+f'''
<main><section><div class="container contact-grid">
<div class="reveal"><h2>Get in Touch</h2>
<p>Looking for expert guidance on workplace technology? Send a message through the form or call us. We do not publish a business email address on this page, so it is not harvested by bots — the form reaches the same team.</p>
<form id="contact-form" method="post" novalidate>
<noscript><p class="form-noscript">Our enquiry form needs JavaScript to work. Please call <a class="link" href="{TEL}">{PHONE}</a>.</p></noscript>
<div class="row"><div class="f"><label for="name">First name *</label><input id="name" name="name" required maxlength="80" placeholder="Enter your first name" autocomplete="given-name" aria-describedby="name-err"><p class="ferr" id="name-err"></p></div>
<div class="f"><label for="phone">Phone</label><input id="phone" name="phone" type="tel" maxlength="30" placeholder="Enter your phone number" autocomplete="tel" aria-describedby="phone-err"><p class="ferr" id="phone-err"></p></div></div>
<div class="f"><label for="email">Email *</label><input id="email" name="email" type="email" required maxlength="120" placeholder="Enter your email" autocomplete="email" aria-describedby="email-err"><p class="ferr" id="email-err"></p></div>
<div class="f"><label for="message">Message *</label><textarea id="message" name="message" required maxlength="3000" placeholder="Tell us about your project" aria-describedby="message-err"></textarea><p class="ferr" id="message-err"></p></div>
<div class="hp" aria-hidden="true"><label for="website">Website</label><input id="website" name="website" type="text" tabindex="-1" autocomplete="off"><label for="company_url">Company URL (leave blank)</label><input id="company_url" name="_honey" type="text" tabindex="-1" autocomplete="off"></div>
<div class="f hcheck" id="hcheck" hidden><label for="hq" id="hq-label">Quick check: what is 3 + 4? *</label><input id="hq" name="hq" inputmode="numeric" maxlength="3" autocomplete="off" aria-describedby="hq-hint hq-err"><p class="hint" id="hq-hint">This helps us block automated spam. Type the answer as a number.</p><p class="ferr" id="hq-err"></p></div>
<button class="btn btn-blue" type="submit" disabled>Submit</button>
<p class="form-note" id="form-note" aria-live="polite">Your message is sent securely to our team. See our <a class="link" href="/privacy-policy/">privacy policy</a>.</p>
</form></div>
<div class="reveal"><h2>Contact details</h2>
<div class="contact-meta">
<div><h3>Sales and general enquiries</h3>
<p><a href="{TEL}">{PHONE}</a></p>
<p><a href="/contact/#contact-form">Send a message via the form</a></p>
<p>{cb('enquiry hours')}</p></div>
<div><h3>Support</h3>
<p><a href="{TEL}">{PHONE}</a></p>
<p>{cb('support hours and how to raise a ticket')}</p>
<p>{cb('support email or portal — do not publish the business inbox on the page')}</p></div>
</div>
<div class="sla-grid" style="margin-bottom:2rem">
<div class="sla"><h3>SLA results</h3><p class="fig">{cb('priority response')}</p><p>{cb('how this is measured')}</p></div>
<div class="sla"><h3>Standard response</h3><p class="fig">{cb('standard response')}</p><p>{cb('how this is measured')}</p></div>
<div class="sla"><h3>Address</h3><p>1st Floor, 1 Bastwick Street<br>London, EC1V 3NU</p></div>
</div>
<div class="enq"><div><h3>Visit us</h3><p style="margin:0;font-size:15px">{ADDR}</p></div>
<div><h3>Follow Us</h3>{SOCIAL}</div></div>
<div class="map"><iframe title="Map: 1 Bastwick Street, London EC1V 3NU" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q=1%20Bastwick%20Street%2C%20London%20EC1V%203NU&amp;z=16&amp;output=embed"></iframe></div>
<p style="margin-top:12px;font-size:14px"><a class="link" href="https://www.google.com/maps/search/?api=1&amp;query=1+Bastwick+Street+London+EC1V+3NU" target="_blank" rel="noopener">Open in Google Maps →</a></p>
</div></div></section>
{POTM}
</main>'''+FOOTER

# ---------- LEGAL
BANNER=''
pages['privacy-policy']=head('Privacy Policy | Business Movers Technology','How Business Movers Technology collects, uses and protects your personal data, and how to exercise your rights under UK data protection law.',path='/privacy-policy/',ld=[crumbs(('Privacy Policy','/privacy-policy/'))])+header('')+page_hero('Privacy Policy','contact-hero.jpg')+f'''
<main><section><div class="container legal">{BANNER}
<h2>Who we are</h2><p>This website is operated by Business Movers Technology ("BMT", "we", "us").</p>
<ul><li>Trading address: {ADDR}.</li><li>We are the data controller for the personal data described in this policy.</li></ul>
<h2>What we collect</h2><ul><li><strong>Enquiries:</strong> details you give us through our contact form, by email or by phone, such as your name, email address, phone number, company and message.</li><li><strong>Website usage:</strong> technical data such as IP address and browser type, which our website host and the third-party services described under Cookies below process when you visit.</li><li><strong>Analytics:</strong> if you accept analytics cookies, Google Analytics collects information about how you use our website, such as the pages you view, how you arrived, your approximate location, and your device and browser. See Cookies below.</li></ul>
<h2>How and why we use it</h2><ul><li>To respond to your enquiry and provide quotes or consultations. Lawful basis: our legitimate interests, or steps taken at your request before entering into a contract.</li><li>To deliver and support services we have agreed to provide. Lawful basis: contract.</li><li>To run, secure and improve our website. Lawful basis: legitimate interests.</li><li>To understand how visitors find and use our website, using Google Analytics, only if you accept analytics cookies. Lawful basis: consent.</li><li>To send occasional updates, only where you have opted in. You can unsubscribe at any time. Lawful basis: consent.</li></ul>
<h2>Sharing</h2><ul><li>We do not sell your personal data.</li><li>We share it only with service providers who help us operate, such as our website host, our contact form provider, our email and IT providers, and Google (for website analytics, only if you accept analytics cookies), and only where necessary.</li><li>We may also share it where the law requires us to.</li><li>Some providers may process data outside the UK. Where they do, we rely on appropriate safeguards, such as the UK International Data Transfer Agreement or adequacy regulations.</li></ul>
<h2>How long we keep it</h2><p>We keep enquiry data only for as long as we need it to deal with your enquiry, and client records for as long as required for contractual, tax and legal purposes. Google Analytics data is kept for 14 months and then deleted automatically.</p>
<h2>Your rights</h2><p>Under UK data protection law you have the right to:</p><ul><li>access your personal data</li><li>correct or erase it</li><li>restrict or object to its processing</li><li>data portability</li><li>withdraw your consent at any time</li></ul>
<p>To exercise any of these rights, contact us: {elink('link','via our contact page')} or call <a class="link" href="{TEL}">{PHONE}</a>. You can also complain to the Information Commissioner's Office (ico.org.uk, 0303 123 1113).</p>
<h2 id="cookies">Cookies</h2><ul><li><strong>Analytics cookies (only with your consent):</strong> we use Google Analytics 4 to understand how visitors find and use our website: the pages viewed, how visitors arrived (for example from a search engine or another website), approximate location (such as country or city) and device and browser type. Google acts as our processor.</li>
<li>These cookies are set only if you select Accept in our cookie banner. Before you choose, or if you select Reject, no analytics cookies are set on your device and Google Analytics receives only basic signals without cookies or identifiers.</li>
<li>The analytics cookies are <strong>_ga</strong>, which distinguishes visitors, and <strong>_ga_*</strong>, which keeps track of a visit (session). They expire after up to 2 years. Google Analytics data is kept for 14 months.</li>
<li>We do not use advertising or marketing cookies. Google Analytics advertising features, including Google signals and ad personalisation, are turned off.</li>
<li>We remember your choice in your browser's local storage (bmt_consent), so we don't ask you again on every page. You can change it at any time with the <button type="button" class="cookie-settings linkbtn">Cookie settings</button> link at the bottom of every page.</li><li>If you send us a message through our contact form, we store only the times it was sent in your browser's local storage (bmt_form_sent) for 24 hours, to limit spam. It contains no personal details.</li><li>The map on our contact page is embedded from Google Maps, which may collect technical data, such as your IP address, under Google's own privacy policy. Our web fonts are hosted on this website, so no font requests go to third parties.</li><li>You can manage cookies through your browser settings.</li></ul>
<h2>Changes</h2><p>We may update this policy from time to time. The latest version will always be on this page.</p>
<h2>Contact</h2><p>Questions about this policy: {elink('link')} · <a class="link" href="{TEL}">{PHONE}</a> · {ADDR}.</p>
</div></section></main>'''+FOOTER
pages['accessibility-statement']=head('Accessibility Statement | Business Movers Tech','Our commitment to making the Business Movers Technology website accessible to everyone, and how to contact us if you have difficulty.',path='/accessibility-statement/',ld=[crumbs(('Accessibility Statement','/accessibility-statement/'))])+header('')+page_hero('Accessibility Statement','contact-hero.jpg')+f'''
<main><section><div class="container legal">{BANNER}
<p>Business Movers Technology wants everyone to be able to use this website. We aim to meet the Web Content Accessibility Guidelines (WCAG) 2.2 at level AA.</p>
<h2>What we do</h2><ul><li>Use clear headings, readable text and sufficient colour contrast.</li><li>Provide text alternatives for images.</li><li>Support keyboard navigation and visible focus states.</li><li>Label form fields clearly.</li><li>Respect reduced-motion settings for animations.</li></ul>
<h2>Known limitations</h2><ul><li>Some project photography and embedded content, such as maps and videos, may not be fully accessible.</li><li>We are working to fix these.</li></ul>
<h2>Feedback and contact</h2><p>If you have difficulty using any part of this website, or need information in a different format, please contact us:</p>
<ul><li><strong>Email:</strong> {elink('link','via our contact page')}</li><li><strong>Phone:</strong> <a class="link" href="{TEL}">{PHONE}</a></li></ul>
</div></section></main>'''+FOOTER

# ---------- 404 (GitHub Pages serves /404.html at any depth, so it relies on the root-absolute paths above)
pages_404=head('Page not found | Business Movers Technology','The page you were looking for could not be found.',path='/').replace('<link rel="canonical" href="'+SITE+'/">','<meta name="robots" content="noindex">').replace('<meta property="og:url" content="'+SITE+'/">','')+header('')+page_hero('Page not found','contact-hero.jpg','Sorry, we couldn’t find that page. It may have moved when we updated our website.')+'''
<main><section><div class="container center"><p>Try one of these instead:</p>
<p class="ctas" style="justify-content:center;display:flex;flex-wrap:wrap;gap:12px;margin-top:18px"><a class="btn btn-blue" href="/">Home</a><a class="btn btn-navy" href="/services/">Services</a><a class="btn btn-navy" href="/projects/">Projects</a><a class="btn btn-navy" href="/contact/">Contact Us</a></p>
</div></section></main>'''+FOOTER

def stub(path, target):
    """Tiny redirect page at <path> pointing at clean URL <target> (root-absolute)."""
    d=os.path.dirname(path)
    if d: os.makedirs(d,exist_ok=True)
    open(path,'w',encoding='utf-8').write(f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>Redirecting…</title>
<link rel="canonical" href="{SITE}{target}"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={target}">
<script>location.replace("{target}"+location.hash)</script></head><body><p><a href="{target}">Continue to Business Movers Technology</a></p></body></html>''')

for f in glob.glob('*.html'): os.remove(f)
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
