#!/usr/bin/env python3
"""Marketing-showcase pages for the BMT preview. Called from build.py."""
import glob, re

CAROLYN_K = "jFmcvxWeu5iYyFmbpdWYuBkY1NXauV2cz12b2Vmcz5CdlNGa"

NAV = [
    ("/", "Home"),
    ("/room-builder/", "Room Builder", True),
    ("/packages/", "Packages"),
    ("/services/", "Services"),
    ("/projects/", "Projects"),
    ("/about-us/", "About"),
    ("/contact/", "Contact"),
]

PROJECTS = [
    {"slug":"carwow-hq","name":"Carwow HQ","loc":"Victoria, London","spec":"Event Spaces",
     "needed":"<p>Carwow's London head office sits in the Verde Building in Victoria, and the whole space needed complete audio visual technology. The meeting rooms had to be ready for the calls and presentations that make up an ordinary working day.</p><p>The office also includes an event space, which needed its own technology to host and run events properly.</p>",
     "how":"<p>BMT delivered the full audio visual installation across the office, from the meeting rooms to the event space. In the meeting rooms, displays, video conferencing and room control come together as one setup, so people can walk in, start a call or share a presentation, and get straight on with the meeting.</p><p>The event space received its own technology alongside the meeting rooms, and the whole project, from installation to handover, ran to a three-week programme.</p>",
     "figure":("3 weeks","from installation to handover"),
     "quotes":[]},
    {"slug":"menzies-aviation","name":"Menzies Aviation","loc":"Heathrow, London","spec":"Microsoft Teams Rooms",
     "needed":"","how":"","figure":None,
     "quotes":[("It has transformed meeting participation from a routine task into an engaging experience that users actively seek out.","Noel V. Pereira","Operational Standards Manager \u2013 Cargo, Menzies Aviation")]},
    {"slug":"garden-court-chambers","name":"Garden Court North","loc":"","spec":"Legal",
     "needed":"","how":"","figure":None,"quotes":[]},
    {"slug":"gridworks","name":"Gridworks","loc":"","spec":"Meeting Rooms",
     "needed":"","how":"","figure":None,"quotes":[]},
    {"slug":"preston-turnbull","name":"Preston Turnbull","loc":"","spec":"Microsoft Teams Rooms",
     "needed":"","how":"","figure":None,
     "quotes":[("The BMT solution has significantly improved our team\u2019s productivity. The integration was seamless and has already had a positive impact on our operations.","Billy White","Events Manager, Preston Turnbull")]},
    {"slug":"venner","name":"Venner Shipley","loc":"","spec":"Professional services",
     "needed":"","how":"","figure":None,"quotes":[]},
    {"slug":"vr-capital","name":"VR Capital","loc":"","spec":"Financial services",
     "needed":"","how":"","figure":None,"quotes":[]},
    {"slug":"wild","name":"Wild","loc":"","spec":"Event Spaces",
     "needed":"","how":"","figure":None,"quotes":[]},
    {"slug":"mfb-solicitors","name":"MFB Solicitors","loc":"","spec":"Legal",
     "needed":"","how":"","figure":None,
     "quotes":[("The AV solution BMT delivered has vastly improved productivity and allowed users to quickly set up Teams calls without IT assistance. I strongly recommend BMT to other law firms or any company looking to enhance its AV equipment, especially if you operate in a listed environment.","Paul Whitting","Telecommunications and Office Facilities, MFB Solicitors")]},
]

WORK_ROWS = [
    ("01","Meeting Rooms &amp; Boardrooms","meeting-rooms",[
        ("vr-capital","Audio visual design and installation across meeting rooms and boardrooms"),
        ("venner",""),("garden-court-chambers",""),("wild",""),("gridworks",""),("menzies-aviation",""),
    ]),
    ("02","Event Spaces","event-spaces",[
        ("carwow-hq","Complete audio visual installation and event space technology"),
        ("wild",""),("mfb-solicitors",""),
    ]),
    ("03","Microsoft Teams Rooms","teams-rooms",[
        ("preston-turnbull",""),("menzies-aviation",""),("mfb-solicitors",""),
    ]),
    ("04","Zoom Rooms","zoom-rooms",[
        ("vr-capital",""),("garden-court-chambers",""),
    ]),
    ("05","Legal","legal",[
        ("garden-court-chambers",""),("mfb-solicitors",""),("preston-turnbull",""),
    ]),
    ("06","Ongoing Support","support",[("gridworks",""),]),
]

SERVICES_FRONT = [
    ("it-support","IT Support &amp; Managed Services","/assets/mkt/icons/it-support.svg",
     "From a laptop that won't connect to Wi-Fi or email that suddenly stops working, to new starters needing their devices and accounts set up, we handle the everyday IT problems that slow businesses down. We can also look after your technology on an ongoing basis, keeping devices, users and systems supported as your business changes."),
    ("microsoft-teams-and-zoom-meeting-rooms","Microsoft Teams and Zoom Meeting Rooms","/assets/mkt/icons/meeting-rooms.svg",
     "When people can't hear each other, cameras don't cover the room properly or joining a call takes five different steps, meetings become harder than they need to be. We bring together screens, cameras, microphones, speakers and room controls to create meeting spaces that are simple to walk into and use."),
    ("enterprise-internet-connectivity","Enterprise Internet Connectivity","/assets/mkt/icons/connectivity.svg",
     "Slow internet, unreliable connections and insufficient bandwidth can affect everything from cloud applications to video meetings. We help provide business-grade connectivity designed around the number of people, devices and technology your workplace needs to support."),
    ("audio-visual-solutions","Audio Visual Solutions","/assets/mkt/icons/av-solutions.svg",
     "Whether it's presenting on a screen, getting clear sound throughout a room or making different AV equipment work together properly, we design technology around what the space actually needs to do. That can include displays, speakers, microphones, presentation technology and integrated AV systems."),
]
SERVICES_MORE = [
    ("cctv-access-control","CCTV &amp; Access Control","/assets/mkt/icons/cctv.svg",
     "From monitoring entrances and important areas to controlling who can enter different parts of the workplace, we help businesses manage physical security through technology. Solutions can include CCTV cameras, access readers and entry-control systems designed around the building."),
    ("digital-signage","Digital Signage","/assets/mkt/icons/digital-signage.svg",
     "Reception screens, internal announcements, company information and branded content can all be managed through digital displays. We help businesses put the right screens in the right places and create a signage setup that's straightforward to manage."),
    ("structured-cabling-network-infrastructure","Structured Cabling &amp; Network Infrastructure","/assets/mkt/icons/cabling.svg",
     "Behind Wi-Fi, meeting rooms, computers and other connected workplace technology is the infrastructure that connects everything together. We help create the network foundation needed for devices and systems to communicate reliably throughout the workplace."),
    ("room-booking-workplace-technology","Room Booking &amp; Workplace Technology","/assets/mkt/icons/room-booking.svg",
     "When people don't know which rooms are available, where they're supposed to work or whether a space has the technology they need, even simple office tasks become frustrating. Room-booking and workplace systems make it easier to find, reserve and use shared spaces."),
    ("wifi-design-heatmapping","Wi-Fi Design &amp; Heatmapping","/assets/mkt/icons/wifi-design.svg",
     "Wi-Fi can be excellent in one part of an office and frustratingly poor a few metres away. We use Wi-Fi design and heatmapping to understand coverage, capacity and potential problem areas, helping create reliable connectivity around where people actually work."),
    ("acoustic-solutions-sound-management","Acoustic Solutions &amp; Sound Management","/assets/mkt/icons/acoustics.svg",
     "Echo, background noise and poor speech clarity can make meeting rooms and collaborative spaces difficult to use, even when the technology itself is working perfectly. We help manage how sound behaves within the space so conversations, calls and presentations are easier to hear."),
]

def build(g):
    V, PHONE, TEL, SITE, ADDR = g["V"], g["PHONE"], g["TEL"], g["SITE"], g["ADDR"]
    pic, jsonld, crumbs = g["pic"], g["jsonld"], g["crumbs"]
    WEBSITE, GA_ID, SOCIAL = g["WEBSITE"], g["GA_ID"], g["SOCIAL"]
    ALT, QUOTES = g["ALT"], g["QUOTES"]
    URL = g["URL"]
    html_esc = g["html"].escape

    URL.update({
        "packages": "/packages/",
        "technology-explained": "/technology-explained/",
        "why-choose-bmt": "/why-choose-bmt/",
        "people": "/people/",
        "product-of-the-month": "/product-of-the-month/",
        "faqs": "/faqs/",
    })

    def head(title, desc, og="assets/img/about-photo.jpg", path="", ld=(), body_class=""):
        url = f"{SITE}{path}"
        try:
            ow, oh = g["dims"]("/" + og)
        except Exception:
            ow, oh = 1600, 900
        return f"""<!doctype html><html lang="en-GB" class="no-js"><head><meta charset="utf-8">
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}
(function(d){{var c;try{{c=localStorage.getItem("bmt_consent")}}catch(e){{}}
d.className=d.className.replace("no-js","js")+(c==="granted"||c==="denied"?"":" cc-ask");
gtag("consent","default",{{analytics_storage:"denied",ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied",wait_for_update:500}});
if(c==="granted")gtag("consent","update",{{analytics_storage:"granted"}})}})(document.documentElement);
gtag("js",new Date());gtag("config","{GA_ID}",{{allow_google_signals:false,allow_ad_personalization_signals:false}});
addEventListener("load",function(){{var s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id={GA_ID}";document.head.appendChild(s)}})</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title><meta name="description" content="{html_esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="en_GB"><meta property="og:site_name" content="Business Movers Technology"><meta property="og:url" content="{url}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{html_esc(desc)}"><meta property="og:image" content="{SITE}/{og}"><meta property="og:image:width" content="{ow}"><meta property="og:image:height" content="{oh}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F3F5FA">
<link rel="preload" href="/assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/assets/img/icon-96.png" type="image/png" sizes="96x96"><link rel="icon" href="/assets/img/icon-192.png" type="image/png" sizes="192x192"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css?v={V}">
{jsonld(ld)}</head><body{f' class="{body_class}"' if body_class else ""}>"""

    CONSENT = """<div class="cc" id="cc" role="region" aria-label="Cookie consent"><p>We use analytics cookies to understand how visitors find and use our site. No advertising cookies.</p>
<div class="cc-b"><button type="button" class="cc-btn" data-cc="granted">Accept</button><button type="button" class="cc-btn" data-cc="denied">Reject</button><a class="cc-l" href="/privacy-policy/#cookies">Privacy policy</a></div></div>"""

    def header(cur):
        items = []
        for item in NAV:
            href, label = item[0], item[1]
            badge = ' <span class="nav-new">New</span>' if len(item) > 2 and item[2] else ""
            cur_attr = ' aria-current="page"' if href == cur else ""
            items.append(f'<li><a href="{href}"{cur_attr}>{label}{badge}</a></li>')
        return f"""<a href="#main" class="skip">Skip to content</a>{CONSENT}
<header class="site-header">
<nav class="nav" aria-label="Main">
<a class="brand" href="/" aria-label="Business Movers Technology home">{pic("/assets/mkt/logo-dark.png","Business Movers Technology","(max-width:960px) 140px, 180px",lazy=False,widths=(360,520,800))}</a>
<ul class="menu" id="menu">{''.join(items)}
<li class="mcontact"><a href="{TEL}">{PHONE}</a><a href="/contact/#contact-form">Send a message</a></li></ul>
<a class="btn btn-dark header-cta" href="/contact/">Talk to BMT <span class="cta-arrow" aria-hidden="true">&rarr;</span></a>
<button class="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="menu"><i></i><i></i><i></i></button>
</nav></header>"""

    def assistant_float():
        return """<div class="float-assist">
<div class="float-card assist-card" id="assist-panel" hidden>
<div class="assist-h">BMT Assistant <span class="dot" aria-hidden="true"></span> <span class="online">Online</span></div>
<p>Hi! Planning a room? I can help you work out the technology it needs.</p>
<a class="btn btn-blue" href="/room-builder/">Open the Room Builder <span aria-hidden="true">&rarr;</span></a>
</div>
<button type="button" class="float-btn" aria-expanded="false" aria-controls="assist-panel" aria-label="Open BMT Assistant"><img src="/assets/mkt/assistant-robot.png" width="60" height="60" alt=""></button>
</div>"""

    FOOTER = f"""<footer class="site-footer"><div class="container">
<div class="need-human">
<button type="button" class="need-human-btn" aria-expanded="false" aria-controls="need-human-panel">Need a human?</button>
<div class="need-human-panel" id="need-human-panel" hidden>
<p>Contact <a class="eml" href="/contact/" data-k="{CAROLYN_K}">Email us via the contact form</a></p>
</div></div>
<div class="fgrid">
<div class="brand-foot">{pic("/assets/mkt/logo-white.png","BMT","120px",widths=(360,520))}<p>Workplace technology partner. Connectivity, IT, audio visual and meeting spaces for businesses across London</p>{SOCIAL}</div>
<div><h2 class="fh">Services</h2><ul>
<li><a href="/services/#enterprise-internet-connectivity">Telecommunications</a></li>
<li><a href="/services/#audio-visual-solutions">Audio Visual</a></li>
<li><a href="/services/#it-support-managed-services">IT Support</a></li>
<li><a href="/services/#acoustic-solutions-sound-management">Acoustic Treatments</a></li>
</ul></div>
<div><h2 class="fh">Company</h2><ul>
<li><a href="/about-us/">About Us</a></li>
<li><a href="/projects/">Projects</a></li>
<li><a href="/room-builder/">Room Builder</a></li>
<li><a href="/faqs/">FAQs</a></li>
<li><a href="/contact/">Contact Us</a></li>
</ul></div>
<div><h2 class="fh">Contact</h2><ul>
<li><a href="{TEL}">{PHONE}</a></li>
<li><a href="/contact/#contact-form">Email us via the contact form</a></li>
<li>1st Floor, 1 Bastwick Street<br>London, EC1V 3NU</li>
</ul></div>
</div>
<div class="fbottom">
<span>&copy; 2026 BMT - Business Movers Technology - London, United Kingdom</span>
<span>
<button type="button" class="cookie-settings">Cookie settings</button>
<a href="/accessibility-statement/">Accessibility</a>
<span class="privacy-box">
<button type="button" class="privacy-d" aria-expanded="false" aria-controls="privacy-panel">Privacy policy</button>
<div class="privacy-panel" id="privacy-panel" hidden><p>We use analytics cookies to understand how visitors find and use our site, and never advertising cookies.</p><p style="margin-top:.6rem"><a class="link" href="/privacy-policy/">Read the full privacy policy</a></p></div>
</span>
</span>
</div>
</div></footer>
{assistant_float()}
<script src="/assets/room-builder.js?v={V}"></script>
<script src="/assets/site.js?v={V}"></script></body></html>"""

    def page_head(title, sub=""):
        sub_html = f"<p>{sub}</p>" if sub else ""
        return f'<header class="page-head"><div class="container"><h1>{title}</h1>{sub_html}</div></header>'

    def svc_item(sid, title, img, body):
        return (
            f'<article class="svc" id="{sid}">'
            f'<img src="{img}" alt="" width="64" height="64">'
            f'<div><h2>{title}</h2><p>{body}</p>'
            f'<a class="text-link" href="/projects/">View related projects <span aria-hidden="true">&rarr;</span></a>'
            f'</div></article>'
        )

    def proj_by_slug(s):
        for p in PROJECTS:
            if p["slug"] == s:
                return p
        return None

    pages = {}

    logos = [
        ("carwow","Carwow","/assets/logos/carwow.png"),
        ("garden-court-north-chambers","Garden Court North Chambers","/assets/logos/garden-court-north-chambers.png"),
        ("preston-turnbull","Preston Turnbull","/assets/logos/preston-turnbull.png"),
        ("venner-shipley","Venner Shipley","/assets/logos/venner-shipley.png"),
        ("wild","Wild","/assets/logos/wild.png"),
    ]
    logo_slides, dots = [], []
    for i, (fid, name, src) in enumerate(logos):
        on = " is-on" if i == 2 else ""
        cur = "true" if i == 2 else "false"
        logo_slides.append(f'<div class="logo-slide{on}">{pic(src, name+" logo", "180px", widths=(240,400))}</div>')
        dots.append(f'<button type="button" data-logo-dot="{i}" aria-label="Show {name}" aria-current="{cur}"></button>')

    tiles = [
        ("01","Connectivity","We help provide business-grade connectivity designed around the number of people, devices and technology your workplace needs to support.","/services/#enterprise-internet-connectivity",""),
        ("02","Wi-Fi &amp; Networking","Fibre, Wi-Fi and network infrastructure built for speed and reliability, so your teams stay connected. A coverage survey shows where the signal drops off, so access points go where people actually work.","/services/#wifi-design-heatmapping",""),
        ("03","Meeting Rooms","We bring together screens, cameras, microphones, speakers and room controls to create meeting spaces that are simple to walk into and use.","/services/#microsoft-teams-and-zoom-meeting-rooms",""),
        ("04","Audio Visual","Reliable audio visual for boardrooms, event spaces and digital signage.","/services/#audio-visual-solutions",""),
        ("05","IT &amp; Support","Managed IT that heads off problems, with cyber security and fast technical support to keep people productive.","/services/#it-support-managed-services",""),
        ("06","Workplace Technology","Acoustic materials and sound management that make rooms sound better and feel more comfortable.","/services/#acoustic-solutions-sound-management","TBD - BMT to confirm scope"),
    ]
    tile_html = ""
    for n, t, b, href, tbd in tiles:
        badge = f'<span class="tbd">{tbd}</span>' if tbd else ""
        tile_html += f'<article class="tile reveal"><span class="num">{n}</span><h3>{t}</h3><p>{b}</p>{badge}<a class="text-link" href="{href}">Explore <span aria-hidden="true">&rarr;</span></a></article>'

    pages["index"] = head(
        "Business Movers Technology | Workplace technology. Brought together.",
        "Moving, expanding or upgrading? One partner for the technology your workplace depends on.",
        "assets/img/about-photo.jpg", "/", [WEBSITE], body_class="has-hero-assist"
    ) + header("/") + f"""
<main id="main">
<section class="hero-c" aria-label="Introduction">
<div class="hero-bg">{pic("/assets/img/about-photo.jpg","A boardroom with an oval timber table, video display and colourful artwork on the walls","100vw",lazy=False,high=True)}</div>
<div class="hero-inner">
<p class="hero-name">Business Movers Technology</p>
<span class="hero-underline" aria-hidden="true"></span>
<h1>Workplace technology. Brought together.</h1>
<p class="hero-lead">Moving, expanding or upgrading? One partner for the technology your workplace depends on.</p>
<a class="btn btn-white" href="/contact/">Talk to BMT <span aria-hidden="true">&rarr;</span></a>
</div>
<div class="hero-assist">
<img class="robot" src="/assets/mkt/assistant-robot.png" width="84" height="84" alt="">
<div class="assist-card">
<div class="assist-h">BMT Assistant <span class="dot" aria-hidden="true"></span> <span class="online">Online</span></div>
<p>Hi! Planning a room? I can help you work out the technology it needs.</p>
<a class="btn btn-blue" href="/room-builder/">Open the Room Builder <span aria-hidden="true">&rarr;</span></a>
</div></div>
</section>

<section class="overview" id="overview"><div class="container overview-grid">
<div class="overview-copy reveal">
<p class="eyebrow">Who we are</p>
<h2>A trusted partner for workplace technology</h2>
<p>At Business Movers Technology, we help organisations create smarter, better-connected workplaces. We design, deliver and support technology solutions that make collaboration easier, improve productivity and provide the reliable infrastructure businesses depend on every day.</p>
<p>From a single meeting room to a complete office fit-out, we provide a fully managed service, from consultancy and design through to installation, project management, training and ongoing support.</p>
<p>Whether you're relocating, refurbishing, expanding or upgrading your workplace technology, Business Movers Technology provides a single trusted partner to manage every stage of your project.</p>
</div>
<div class="how-card reveal">
<h3>One partner from first conversation to day-one go-live and beyond.</h3>
<div class="how-steps">
<div class="how-step"><span class="num">01</span><div><h4>Survey</h4><p>We start on site, or from the plans if the building isn't built yet, to understand your spaces, people and goals.</p></div></div>
<div class="how-step"><span class="num">02</span><div><h4>Design</h4><p>We design rooms that are consistent and easy to use, and resilient connectivity, and pick the platform and products that suit how you work.</p></div></div>
<div class="how-step"><span class="num">03</span><div><h4>Install</h4><p>Our engineers install and test everything and manage the work around your programme, so you're ready to go on completion day.</p></div></div>
<div class="how-step"><span class="num">04</span><div><h4>Support</h4><p>Training at handover, then ongoing help: remote support, onsite engineers, firmware and security updates and warranty management.</p></div></div>
</div>
</div>
</div>
<div class="container">
<div class="why-row">
<div class="why-box reveal"><h3>30+ years. Each.</h3><p>Chris and Rob have each spent more than 30 years growing and evolving alongside the workplace technology industry.</p></div>
<div class="why-box reveal"><h3>One point of contact that understands your project.</h3></div>
</div>
<div class="who-band reveal">
<div><p class="eyebrow">Who we work with</p>
<p>We work with property companies, landlords, fit-out specialists, project managers, architects and businesses across the UK, helping them create modern, connected workplaces that people enjoy using.</p></div>
<a class="btn btn-dark" href="/contact/">Talk to BMT <span aria-hidden="true">&rarr;</span></a>
</div>
</div></section>

<section class="partner-block"><div class="container">
<hr class="rule" style="margin-inline:auto">
<h2>One technology partner. One connected workplace.</h2>
<div class="dispatch reveal">
<div class="dispatch-time"><span class="live">London dispatch &middot; Live status</span><strong>1 hr 17 min</strong></div>
<div class="dispatch-copy"><p class="punch">Because a &pound;50M pitch shouldn't stall over a dead cable.</p>
<p>One of London's fastest tech concierges, on-site before your espresso gets cold.</p></div>
<a class="btn btn-ghost-light" href="/contact/?intent=support#contact-form">Get Priority Tech Support <span aria-hidden="true">&rarr;</span></a>
</div>
<div class="tiles">{tile_html}</div>
</div></section>

<section class="logos-sec" id="logos"><div class="container">
<hr class="rule" style="margin-inline:auto">
<h2>Trusted by organisations across London</h2>
<p>Supporting landlords, occupiers and project teams with workplace technology from concept through to ongoing support.</p>
<div class="logo-stage" data-logo-rotator>
<p class="now">Now showing</p>
{''.join(logo_slides)}
<div class="logo-dots">{''.join(dots)}</div>
<p style="font-size:.8rem;margin-top:.4rem;color:var(--muted)">Auto-rotates every 3 seconds</p>
</div>
<a class="btn btn-dark" href="/projects/">See our work</a>
</div></section>

<section class="potm-home"><div class="container">
<hr class="rule" style="margin-inline:auto">
<h2 class="center" style="margin-bottom:1.2rem">Product of the Month</h2>
<div class="potm-card reveal">
<div class="potm-visual">
<span class="tag">December 2026</span>
{pic("/assets/mkt/potm-a40.jpg","Yealink MeetingBar A40 beneath a display showing a four-way video call","(max-width:800px) 90vw, 28rem",widths=(600,900,1400))}
<p class="installed">Installed by BMT at Menzies Aviation, Heathrow</p>
</div>
<div class="potm-copy">
<p class="eyebrow">Yealink</p>
<h3>MeetingBar A40</h3>
<p>All-in-one video bar for small to medium meeting rooms</p>
<div class="potm-stats"><span>2 &times; 48MP<small>camera lenses</small></span><span>8<small>built-in microphones</small></span><span>Teams &amp; Zoom<small>built in</small></span></div>
<p>Most meeting rooms don't need a rack full of equipment to run a great call. They need one well-designed device that quietly handles everything in the background, and that's exactly what the Yealink MeetingBar A40 does. It brings the camera, microphones and speakers together in one.</p>
<a class="text-link" href="/product-of-the-month/">Read more <span aria-hidden="true">&rarr;</span></a>
</div>
</div>
</div></section>

<section class="cta-close"><div class="container">
<div class="cta-card reveal">
<h2>What's next for your workplace?</h2>
<div class="cta-actions">
<a class="btn btn-dark" href="/contact/">Start a conversation <span aria-hidden="true">&rarr;</span></a>
<a class="btn btn-ghost" href="{TEL}">or call {PHONE}</a>
</div>
</div></div></section>
</main>
""" + FOOTER

    pages["room-builder"] = head(
        "Room Builder | From empty room to ready for work | BMT",
        "You tell us what the room needs to do. We work out the technology.",
        "assets/mkt/rb/canvas.jpg", "/room-builder/",
        [crumbs(("Room Builder","/room-builder/"))]
    ) + header("/room-builder/") + f"""
<main id="main" class="rb-page">
{page_head("From empty room to ready for work.")}
<div class="container">
<p class="rb-tagline">You tell us what the room needs to do. We work out the technology.</p>
<div class="rb-layout">
<div class="rb-canvas-wrap">
<div id="rb-stage" class="rb-stage">
<div class="rb-svg-host"></div>
<p class="rb-live-cap sr-only" aria-live="polite"></p>
<p class="rb-status" aria-live="polite">An empty room, ready to plan.</p>
<div class="rb-step-track" role="progressbar" aria-valuemin="1" aria-valuemax="4" aria-valuenow="1" aria-label="Room Builder progress"><span class="rb-step-fill"></span></div>
<ol class="rb-steps">
<li><button type="button" class="rb-step is-on" data-step="0"><span class="n">01</span>Empty room</button></li>
<li><button type="button" class="rb-step" data-step="1"><span class="n">02</span>Cabling</button></li>
<li><button type="button" class="rb-step" data-step="2"><span class="n">03</span>Connectivity</button></li>
<li><button type="button" class="rb-step" data-step="3"><span class="n">04</span>Screens &amp; camera</button></li>
</ol>
<div class="rb-canvas-nav">
<button type="button" class="btn btn-ghost-light" id="rb-back">Back</button>
<button type="button" class="btn btn-blue" id="rb-next">Next</button>
</div>
</div>
</div>
<aside class="rb-panel" id="room-builder">
<h2>Choose your tech</h2>
<p data-rb-blurb>Set the size and how many people sit here.</p>
<p class="eyebrow">Room size</p>
<div class="rb-seg" role="radiogroup" aria-label="Room size">
<button type="button" role="radio" data-size="0" aria-checked="false">Huddle</button>
<button type="button" role="radio" data-size="1" class="is-on" aria-checked="true">Meeting room</button>
<button type="button" role="radio" data-size="2" aria-checked="false">Boardroom</button>
</div>
<p class="eyebrow">Seats</p>
<div class="slider"><label>Seats <span data-out="seats">8</span></label>
<input type="range" name="rb-seats" min="4" max="14" step="2" value="8" aria-label="Number of seats"></div>
<p class="eyebrow">Category</p>
<div class="cats">
<button type="button" class="is-on" data-cat-key="displays" aria-pressed="true">Displays</button>
<button type="button" class="is-on" data-cat-key="audio" aria-pressed="true">Audio</button>
<button type="button" class="is-on" data-cat-key="cameras" aria-pressed="true">Cameras</button>
<button type="button" class="is-on" data-cat-key="networking" aria-pressed="true">Networking</button>
<button type="button" data-cat-key="hubs" aria-pressed="false">Smart hubs</button>
</div>
<div data-when="3">
<p class="eyebrow">In this room</p>
<div class="toggles">
<label class="toggle"><input type="checkbox" name="add-camera" checked> Add camera</label>
<label class="toggle"><input type="checkbox" name="mount-displays" checked> Mount displays</label>
<label class="toggle"><input type="checkbox" name="ceiling-audio" checked> Ceiling audio</label>
<label class="toggle"><input type="checkbox" name="booking-panel"> Booking panel</label>
</div>
<div class="slider"><label>Screen size <span data-out="screen">2 &times; 75&quot;</span></label>
<input type="range" name="screen" min="0" max="3" value="2" aria-label="Screen size"></div>
<div class="slider"><label>Mic range <span data-out="mic">6 m</span></label>
<input type="range" name="mic" min="0" max="3" value="2" aria-label="Mic range"></div>
</div>
<div data-when="2">
<p class="eyebrow">Coverage</p>
<div class="slider"><label>Wi-Fi coverage <span data-out="wifi">Whole room</span></label>
<input type="range" name="wifi" min="0" max="2" value="2" aria-label="Wi-Fi coverage"></div>
</div>
<p class="eyebrow">Your setup</p>
<div class="setup" id="rb-setup"></div>
<div class="rb-actions">
<button type="button" class="btn btn-ghost" data-rb="reset">Reset</button>
<button type="button" class="btn btn-ghost" data-rb="undo">Undo</button>
<a class="btn btn-blue" href="/contact/?setup=1#contact-form" id="rb-quote">Request a quote for this setup <span aria-hidden="true">&rarr;</span></a>
</div>
</aside>
</div>
<div class="rb-lower">
<div>
<h2>You tell us what the room needs to do. We work out the technology.</h2>
<p><a class="text-link" href="/projects/">See our projects <span aria-hidden="true">&rarr;</span></a></p>
</div>
<div class="assist-card">
<div class="assist-h">BMT Assistant <span class="dot" aria-hidden="true"></span> <span class="online">Online</span></div>
<p>Hi! Tell me what the room needs to do and I can help you plan the technology.</p>
<div class="rb-actions">
<a class="btn btn-ghost" href="/room-builder/#room-builder">Plan a room</a>
<a class="btn btn-blue" href="/contact/#contact-form">Get a quote</a>
</div>
</div>
</div>
</div>
</main>
""" + FOOTER

    pkg_defs = [
        ("01","complete","The Complete Room",["AV","Camera","Microphones","Display","Connectivity","Acoustics"],"complete.jpg","A 3D boardroom with a large display, camera, table and acoustic panels"),
        ("02","clearer","The Clearer Room",["Acoustic panels/treatments","Meeting-room audio"],"clearer.jpg","A 3D boardroom with acoustic panels and meeting-room audio"),
        ("03","hybrid","The Hybrid Room",["Display","Video bar/camera","Microphones","Room controls"],"hybrid.jpg","A 3D hybrid meeting room with a display, video bar and table microphones"),
        ("04","connected","The Connected Room",["Wi-Fi","Network/connectivity","Underlying infrastructure"],"connected.jpg","A 3D meeting room with a network rack and ceiling infrastructure"),
    ]
    pkg_html = ""
    for num, slug, title, tags, img, alt in pkg_defs:
        tag_html = "".join(f"<span>{t}</span>" for t in tags)
        pkg_html += (
            f'<article class="pkg-card reveal" id="{slug}"><div class="pkg-photo"><span class="num">{num}</span>'
            f'{pic(f"/assets/mkt/packages/{img}", alt, "(max-width:800px) 92vw, 36vw", widths=(700,1100,1400))}'
            f'<a class="btn btn-blue" href="/contact/?package={slug}#contact-form">Get a quote <span aria-hidden="true">&rarr;</span></a></div>'
            f"<h2>{title}</h2><div class=\"pkg-tags\">{tag_html}</div></article>"
        )
    pages["packages"] = head(
        "Room Packages | BMT",
        "You tell us what the room needs to do. We work out the technology.",
        "assets/mkt/packages/complete.jpg","/packages/",
        [crumbs(("Packages","/packages/"))]
    ) + header("/packages/") + f"""
<main id="main">
{page_head("Room Packages","You tell us what the room needs to do. We work out the technology.")}
<div class="container section section-flush">
<div class="pkg-grid">{pkg_html}</div>
<div class="cta-card" style="margin-top:2.5rem">
<div><h2>Not sure what your rooms need?</h2></div>
<div class="cta-actions">
<a class="btn btn-dark" href="/room-builder/">Try the Room Builder</a>
<a class="btn btn-ghost" href="/contact/">Talk to BMT</a>
</div></div>
</div>
</main>
""" + FOOTER

    front = "".join(svc_item(*s) for s in SERVICES_FRONT)
    more = "".join(svc_item(*s) for s in SERVICES_MORE)
    pages["services"] = head(
        "What We Do | Workplace technology services | BMT",
        "We bring together the technologies that modern businesses need.",
        "assets/img/about-photo.jpg","/services/",
        [crumbs(("What We Do","/services/"))]
    ) + header("/services/") + f"""
<main id="main">
{page_head("What We Do","We bring together the technologies that modern businesses need.")}
<div class="container section section-flush">
<div class="svc-list">{front}</div>
<div class="see-all">
<button type="button" class="see-all-label" data-open-more aria-expanded="false" aria-controls="more-services">See all we do <span aria-hidden="true">&darr;</span></button>
</div>
<div class="svc-list" id="more-services" hidden>{more}</div>
</div>
</main>
""" + FOOTER

    def tech_item(img, title, body, link_label=None, href=None, tbd=False):
        if href:
            link = f'<a class="text-link" href="{href}">See this in a BMT project <span aria-hidden="true">&rarr;</span> {link_label or ""}</a>'
        elif tbd:
            link = '<span class="text-link" style="color:var(--muted)">See this in a BMT project <span aria-hidden="true">&rarr;</span></span> <span class="tbd-tag">TBD Project to confirm</span>'
        else:
            link = ""
        return f'<article class="svc"><img src="{img}" alt="" width="64" height="64"><div><h3>{title}</h3><p>{body}</p>{link}</div></article>'

    tech_av = [
        tech_item("/assets/mkt/icons/vc-camera.svg","Video Conferencing Camera",
            "The camera that shows the people in the room to everyone joining remotely. The best ones follow whoever is speaking and adjust the shot automatically, so remote colleagues always see the right person without anyone touching a remote.",
            "Menzies Aviation","/projects/menzies-aviation/"),
        tech_item("/assets/mkt/icons/room-mics.svg","Room Microphones",
            "The microphones that pick up everyone's voice in the room, not just the people sitting closest to the screen. Good room audio means nobody has to lean in or raise their voice to be heard on a call.",
            "VR Capital","/projects/vr-capital/"),
        tech_item("/assets/mkt/icons/display-screens.svg","Display Screens",
            "The screens on the wall that show the call, a presentation or both. In a well-designed room, people can see the content clearly from every seat.",
            "Menzies Aviation","/projects/menzies-aviation/"),
        tech_item("/assets/mkt/icons/touchscreen.svg","Interactive Touchscreen",
            "A display you can write on, sketch on and share, so the people in the room and the people joining remotely can work on the same thing at the same time.",
            "Preston Turnbull","/projects/preston-turnbull/"),
        tech_item("/assets/mkt/icons/digital-signage.svg","Digital Signage",
            "Screens used to share information around a workplace: visitor welcome, wayfinding, company news or room status, managed from a single place.",
            "VR Capital","/projects/vr-capital/"),
        tech_item("/assets/mkt/icons/acoustic-treatment.svg","Acoustic Treatment",
            "Materials and treatments that stop a room from echoing, so speech stays clear for the people in the room and the people on the call.",
            tbd=True),
    ]
    tech_it = [
        tech_item("/assets/mkt/icons/wireless-ap.svg","Wireless Access Point",
            "One of the devices that provides Wi-Fi around your workplace. Where these are positioned matters, particularly in larger or more complicated spaces where people need reliable connectivity as they move around.",
            tbd=True),
        tech_item("/assets/mkt/icons/wifi-heatmap.svg","Wi-Fi Heatmapping",
            "A survey that maps how strong the Wi-Fi signal is in every part of the office. It shows exactly where coverage drops off, so access points can be placed where people actually work instead of wherever is easiest to fit them.",
            tbd=True),
        tech_item("/assets/mkt/icons/cabling.svg","Structured Cabling",
            "The hidden network of cables that connects rooms, desks, access points and equipment together. It is the foundation the rest of the technology sits on.",
            tbd=True),
        tech_item("/assets/mkt/icons/it-support.svg","Managed IT Support",
            "Ongoing help that keeps laptops, accounts and systems working day to day, and steps in quickly when something goes wrong.",
            tbd=True),
        tech_item("/assets/mkt/icons/cctv.svg","CCTV &amp; Access Control",
            "Cameras that keep an eye on important areas, and entry systems that control who can go where in the building. Together they help a business protect its people, its space and its technology.",
            tbd=True),
    ]
    tech_ms = [
        tech_item("/assets/mkt/icons/teams-zoom.svg","Microsoft Teams &amp; Zoom Rooms",
            "A meeting room set up to run Microsoft Teams or Zoom on its own dedicated equipment. People walk in, join with a tap and the meeting starts, without anyone plugging in a laptop or hunting for the right cable.",
            "Preston Turnbull","/projects/preston-turnbull/"),
        tech_item("/assets/mkt/icons/video-bar.svg","Video Bar",
            "A single slim unit that combines the camera, microphones and speakers, usually mounted just below the screen. It's the simplest way to turn a small or medium meeting room into a room ready for video calls.",
            "Menzies Aviation","/projects/menzies-aviation/"),
        tech_item("/assets/mkt/icons/booking-panel.svg","Room Booking Panel",
            "A small screen outside each meeting room showing whether it's free and when it's next booked. People can see at a glance which rooms are available, so nobody walks into a meeting that's already in progress.",
            "Menzies Aviation","/projects/menzies-aviation/"),
    ]
    pages["technology-explained"] = head(
        "Technology Explained | BMT",
        "The technology behind every BMT room, in plain English.",
        "assets/img/about-photo.jpg","/technology-explained/",
        [crumbs(("Technology Explained","/technology-explained/"))]
    ) + header("/technology-explained/") + f"""
<main id="main">
{page_head("Technology Explained","The technology behind every BMT room, in plain English.")}
<div class="container section section-flush">
<div class="group-banner"><span class="gnum">01</span><h2 style="display:inline">AV</h2><p>The screens, cameras and sound that make meetings and presentations work.</p></div>
<div class="svc-list">{''.join(tech_av)}</div>
<div class="group-banner"><span class="gnum">02</span><h2 style="display:inline">IT &amp; Connectivity</h2><p>The network, Wi-Fi and support that keep everything else running.</p></div>
<div class="svc-list">{''.join(tech_it)}</div>
<div class="group-banner"><span class="gnum">03</span><h2 style="display:inline">Meeting Spaces</h2><p>The rooms where it all comes together, built to be simple to walk into and use.</p></div>
<div class="svc-list">{''.join(tech_ms)}</div>
<div class="cta-card" style="margin-top:2.5rem">
<div><h2>Not sure what your rooms need?</h2></div>
<div class="cta-actions">
<a class="btn btn-dark" href="/room-builder/">Try the Room Builder</a>
<a class="btn btn-ghost" href="/contact/">Talk to BMT</a>
</div></div>
</div>
</main>
""" + FOOTER

    pages["why-choose-bmt"] = head(
        "Why Choose BMT","Why organisations across London work with Business Movers Technology.",
        "assets/mkt/why/sneaker.png","/why-choose-bmt/",
        [crumbs(("Why Choose BMT","/why-choose-bmt/"))]
    ) + header("/why-choose-bmt/") + f"""
<main id="main">
{page_head("Why Choose BMT")}
<div class="container">
<article class="proof">
<div class="proof-copy reveal">
<p class="kicker">1 hr 17 min</p>
<h2>From phone answered to engineer on site.</h2>
<p class="pill-note">One of the fastest response times in London.</p>
<p>When it comes to technology issues, speed matters just as much as quality, and we don't think you should have to sacrifice either. Our average response time is just 1 hour and 17 minutes from answering your call to an engineer arriving on site, because when technology stops your workplace from working, waiting several business days for someone to look at the ticket isn't good enough.</p>
</div>
<div class="proof-vis reveal">{pic("/assets/mkt/why/sneaker.png","Line drawing of a sneaker in a pale circle","(max-width:800px) 70vw, 22rem",widths=(400,800))}</div>
</article>
<article class="proof alt">
<div class="proof-vis reveal">{pic("/assets/mkt/why/hand.png","A waving hand in a pale circle","(max-width:800px) 70vw, 22rem",widths=(400,800))}</div>
<div class="proof-copy reveal">
<h2>Tired of never getting through to a human? <span style="color:var(--blue)">With BMT, you can.</span></h2>
<p>When you have a technology problem, the last thing you need is another problem just trying to report it. Our phones are answered by real people, not an AI triage system, so you can explain what's wrong and get straight to someone who can help.</p>
<p>AI has revolutionised the workplace, and while we'll continue to evolve with it, we'll never do so at the expense of the people who rely on us.</p>
<p class="pull">One call. One email. A clear route to a solution.</p>
</div>
</article>
<article class="proof">
<div class="proof-copy reveal">
<p class="kicker">30+ years. Each.</p>
<h2>Experience that's stayed close to the work.</h2>
<p>Chris and Rob have each spent more than 30 years growing and evolving alongside the workplace technology industry. They created BMT because they wanted to stay hands-on with their projects, close to their clients and involved in the work from beginning to end.</p>
<p>That thinking still shapes how BMT works today. One point of contact that understands your project. No being passed between five different project managers. No repeatedly explaining what you need to someone new.</p>
<p class="pull">Just clarity, focus and decades of experience behind every decision.</p>
</div>
<div class="proof-vis reveal">{pic("/assets/mkt/why/books.png","Line drawing of a stack of books and an open book in a pale circle","(max-width:800px) 70vw, 22rem",widths=(400,800))}</div>
</article>
</div>
</main>
""" + FOOTER

    def work_row(num, title, hid, items):
        slides = []
        for i, (slug, blurb) in enumerate(items):
            p = proj_by_slug(slug)
            if not p:
                continue
            alts = ALT.get(slug, [p["name"]])
            on = " is-on" if i == 0 else ""
            meta = "Financial services" if slug == "vr-capital" else p["spec"]
            cap = blurb or ""
            slides.append(
                f'<article class="ss-slide{on}"><a class="ss-card" href="/projects/{slug}/">'
                f'{pic(f"/assets/projects/{slug}/card.jpg", html_esc(alts[0]), "(max-width:800px) 92vw, 50vw", widths=(600,1000,1600))}'
                f'<div class="ss-cap"><p class="meta">{meta}</p><h3>{p["name"]}</h3><p>{cap}</p>'
                f'<span class="text-link">View project <span aria-hidden="true">&rarr;</span></span></div></a></article>'
            )
        return f"""<section class="work-row" id="{hid}"><div class="container">
<p class="eyebrow">{num}</p>
<h2>{title}</h2>
<div class="slideshow" data-slideshow>
{''.join(slides)}
<div class="ss-nav">
<button type="button" data-ss="prev" aria-label="Previous project">&#8249;</button>
<button type="button" data-ss="next" aria-label="Next project">&#8250;</button>
</div>
</div></div></section>"""

    rows_html = "".join(work_row(*r) for r in WORK_ROWS)
    pages["projects"] = head(
        "See Our Work | Nine projects. Six specialisms. | BMT",
        "Nine projects. Six specialisms.",
        "assets/img/projects-hero.jpg","/projects/",
        [crumbs(("See Our Work","/projects/"))]
    ) + header("/projects/") + f"""
<main id="main">
<section class="page-hero-photo">
<div class="bg">{pic("/assets/img/projects-hero.jpg","A wood-panelled room at Garden Court Chambers with displays and conference tables","100vw",high=True)}</div>
<div class="container"><p class="eyebrow" style="color:#fff">See Our Work</p>
<h1>Nine projects. Six specialisms.</h1></div>
</section>
{rows_html}
</main>
""" + FOOTER

    for i, p in enumerate(PROJECTS):
        s = p["slug"]
        nxt = PROJECTS[(i + 1) % len(PROJECTS)]
        alts = ALT.get(s, [p["name"]])
        gal = sorted(glob.glob(f"assets/projects/{s}/g*.jpg"), key=lambda x: int(re.findall(r"g(\d+)", x)[-1]))
        ghtml = ""
        if gal:
            figs = []
            for j, gf in enumerate(gal):
                alt = alts[j + 1] if j + 1 < len(alts) else alts[0]
                wide = " wide" if j == len(gal) - 1 and len(gal) % 2 == 1 else ""
                figs.append('<figure class="%s">%s</figure>' % (wide, pic("/"+gf, html_esc(alt), "(max-width:800px) 92vw, 46vw", cls="gallery-img", widths=(600,1000,1600), attrs=' data-full="/%s"' % gf)))
            ghtml = '<div class="gallery">' + "".join(figs) + "</div>"
        needed = p["needed"] or '<p><span class="tbd">TBD</span> Engineer interview still needed for this project.</p>'
        how = p["how"] or '<p><span class="tbd">TBD</span> Engineer interview still needed for this project.</p>'
        fig = ""
        if p["figure"]:
            fig = f'<div class="figure-box"><strong>{p["figure"][0]}</strong> {p["figure"][1]}</div>'
        testi = ""
        if p["quotes"]:
            q, n, r = p["quotes"][0]
            testi = (
                '<div class="testimonial"><button type="button" aria-expanded="false" data-testimonial>'
                'See what they said about working with BMT <span aria-hidden="true">&#9662;</span></button>'
                f'<div class="t-body" hidden><blockquote><p>{q}</p><cite><strong>{n}</strong>, {r}</cite></blockquote></div></div>'
            )
        loc = " &middot; ".join(x for x in (p["loc"], p["spec"]) if x)
        URL[f"project-{s}"] = f"/projects/{s}/"
        pages[f"project-{s}"] = head(
            f"{p['name']} | BMT Projects",
            f"{p['name']} \u2014 a Business Movers Technology project.",
            f"assets/projects/{s}/hero.jpg", f"/projects/{s}/",
            [crumbs(("See Our Work","/projects/"),(p["name"], f"/projects/{s}/"))]
        ) + header("/projects/") + f"""
<main id="main" class="proj"><div class="container">
<a class="back-link" href="/projects/">&larr; See our work</a>
<h1>{p["name"]}</h1>
<hr class="rule">
<p>{loc}</p>
<div class="proj-hero-img">{pic(f"/assets/projects/{s}/hero.jpg", html_esc(alts[0]), "92vw", high=True, widths=(800,1200,2000))}</div>
<div class="proj-grid">
<section><p class="eyebrow">What they needed</p>{needed}</section>
<section><p class="eyebrow">How we made it work</p>{how}{fig}</section>
</div>
{ghtml}
{testi}
<div class="next-proj">
<a class="text-link" href="/projects/{nxt["slug"]}/">Next project: {nxt["name"]} <span aria-hidden="true">&rarr;</span></a>
</div>
<div class="cta-card">
<div><h2>Planning something similar?</h2></div>
<div class="cta-actions">
<a class="btn btn-dark" href="/contact/">Talk to BMT <span aria-hidden="true">&rarr;</span></a>
<a class="btn btn-ghost" href="{TEL}">Call {PHONE}</a>
</div></div>
</div></main>
<div class="lightbox" role="dialog" aria-label="Image preview"><img alt=""></div>
""" + FOOTER

    qhtml = []
    for i, (q, n, r) in enumerate(QUOTES):
        on = " is-on" if i == 0 else ""
        qhtml.append(f'<div class="q{on}"><blockquote>&ldquo;{q}&rdquo;</blockquote><cite><strong>{n}</strong><br>{r}</cite></div>')
    pages["about"] = head(
        "About Us | Business Movers Technology",
        "Smarter, better-connected workplaces.",
        "assets/img/about-photo.jpg","/about-us/",
        [crumbs(("About Us","/about-us/"))]
    ) + header("/about-us/") + f"""
<main id="main">
<section class="page-hero-photo no-overlay">
<div class="bg">{pic("/assets/img/about-photo.jpg","A boardroom with an oval timber table, video display and colourful artwork on the walls","100vw",high=True)}</div>
<div class="container"><p class="eyebrow" style="color:#fff">About Us</p>
<h1>Smarter, better-connected workplaces.</h1></div>
</section>
<section class="section"><div class="container about-grid">
<div class="reveal">
<p class="eyebrow">Who we are</p>
<h2>A trusted partner for workplace technology</h2>
<p>At Business Movers Technology, we help organisations create smarter, better-connected workplaces. We design, deliver and support technology solutions that make collaboration easier, improve productivity and provide the reliable infrastructure businesses depend on every day.</p>
<p>From a single meeting room to a complete office fit-out, we provide a fully managed service, from consultancy and design through to installation, project management, training and ongoing support.</p>
<p>Whether you're relocating, refurbishing, expanding or upgrading your workplace technology, Business Movers Technology provides a single trusted partner to manage every stage of your project.</p>
<p>Chris and Rob have each spent more than 30 years growing and evolving alongside the workplace technology industry. They created BMT because they wanted to stay hands-on with their projects, close to their clients and involved in the work from beginning to end.</p>
</div>
<div class="reveal">{pic("/assets/img/about-photo.jpg","The BMT boardroom","(max-width:800px) 92vw, 40vw",widths=(800,1200))}</div>
</div>
<div class="container">
<div class="mission reveal"><p>Our mission is simple: to deliver technology that enables people to communicate better, collaborate more effectively and work smarter.</p></div>
<p style="margin:1rem 0 2rem"><a class="text-link" href="/services/">What We Do <span aria-hidden="true">&rarr;</span></a> &nbsp; <a class="text-link" href="/why-choose-bmt/">Why Choose BMT <span aria-hidden="true">&rarr;</span></a></p>
<h2>Because You Don't Just Need To Take Our Word For It</h2>
<div class="quotes-rotator" data-quotes>{''.join(qhtml)}</div>
<p style="margin-top:1.2rem"><a class="text-link" href="/people/">The people behind BMT <span aria-hidden="true">&rarr;</span></a></p>
</div></section>
</main>
""" + FOOTER

    pages["people"] = head(
        "The People Behind BMT",
        "30+ years. Each. Experience isn't something we've added to the story. It's what BMT was built on.",
        "assets/img/about-photo.jpg","/people/",
        [crumbs(("About Us","/about-us/"),("People Behind BMT","/people/"))]
    ) + header("/people/") + f"""
<main id="main">
{page_head("30+ years. Each.","Experience isn't something we've added to the story. It's what BMT was built on.")}
<div class="container section section-flush">
<div class="people-grid">
<article class="person reveal">
<div class="avatar">CH<p class="tbd-photo">Photo TBD</p></div>
<h2>Chris Holland</h2>
<p style="color:var(--ink);font-weight:650;margin:.2rem 0 .6rem">Co-Founder &amp; Director</p>
<p>Over 30 years working across workplace technology, telecoms and AV.</p>
<p style="margin-top:1rem"><span class="btn btn-ghost" aria-disabled="true">Meet Chris on LinkedIn <span aria-hidden="true">&rarr;</span> <span class="tbd">TBD</span></span></p>
</article>
<article class="person reveal">
<div class="avatar">RB<p class="tbd-photo">Photo TBD</p></div>
<h2>Rob Boyne</h2>
<p style="color:var(--ink);font-weight:650;margin:.2rem 0 .6rem">Director</p>
<p>Over 30 years working across business technology, connectivity, telecoms and AV.</p>
<p style="margin-top:1rem"><span class="btn btn-ghost" aria-disabled="true">Meet Rob on LinkedIn <span aria-hidden="true">&rarr;</span> <span class="tbd">TBD</span></span></p>
</article>
</div>
</div>
</main>
""" + FOOTER

    pages["product-of-the-month"] = head(
        "Yealink MeetingBar A40 | Product of the Month | BMT",
        "The Yealink MeetingBar A40, Product of the Month for December 2026, installed by BMT at Menzies Aviation, Heathrow.",
        "assets/mkt/potm-a40.jpg","/product-of-the-month/",
        [crumbs(("Product of the Month","/product-of-the-month/"))]
    ) + header("/product-of-the-month/") + f"""
<main id="main">
<div class="container proj">
<a class="back-link" href="/">&larr; Back to home</a>
<p class="eyebrow">Product of the Month &middot; December 2026</p>
<p class="eyebrow" style="letter-spacing:.16em">Yealink</p>
<h1>MeetingBar A40</h1>
<hr class="rule">
<p>All-in-one video bar &middot; Small to medium meeting rooms</p>
<p>Installed by BMT at Menzies Aviation, Heathrow</p>
<div class="proj-hero-img" style="background:#E8EEF8;padding:1.5rem">
{pic("/assets/mkt/potm-a40.jpg","Yealink MeetingBar A40 beneath a display showing a four-way video call","92vw",high=True,widths=(800,1200,1400))}
</div>
<div class="potm-stats-row">
<div class="stat"><strong>2 &times; 48MP</strong><span>camera lenses</span></div>
<div class="stat"><strong>120&deg;</strong><span>field of view</span></div>
<div class="stat"><strong>8 mics</strong><span>6 m voice pickup</span></div>
<div class="stat"><strong>Teams &amp; Zoom</strong><span>certified</span></div>
</div>
<div class="prose">
<h2>How it works</h2>
<p>The MeetingBar A40 is an all-in-one video bar, which means everything a meeting room needs to run a video call lives inside one slim unit that sits beneath the screen. The camera, the microphones, the speakers and the computer that runs the meeting are all built in, so instead of a table covered in cables and separate boxes, the room gets a single device that does the whole job.</p>
<p>The camera is where it gets clever. Two 48MP lenses work side by side, and the A40 combines their images into one sharper, more detailed picture across a wide 120&deg; view that covers the people around the table.</p>
<p>AI in the bar handles the rest: auto framing, speaker tracking and IntelliFocus keep the shot on whoever is talking, without anyone in the room touching a remote.</p>
<p>Sound is built in too. Eight microphones pick up voices from up to 6 metres away, and two 10W speakers play the far end of the call back into the room, so people can hear and be heard without extra kit on the table.</p>
<h3>Inside the bar</h3>
<ul>
<li>Two 48MP lenses, 120&deg; field of view</li>
<li>8-mic array with 6 m voice pickup</li>
<li>Electric privacy shutter</li>
<li>Auto framing, speaker tracking and IntelliFocus</li>
<li>Two 10W speakers</li>
<li>Native Teams and Zoom</li>
</ul>
<h2>Why it's our pick</h2>
<p>Most meeting rooms don't need a rack full of equipment to run a great call. They need one well-designed device that quietly handles everything in the background, and that's exactly what the Yealink MeetingBar A40 does.</p>
<p>It brings the camera, microphones, speakers and the computer that runs the meeting together in a single bar, so the room stays simple to use and simple to support.</p>
<p><strong>1 device</strong> in place of a separate camera, microphones, speakers and computer.</p>
<h2>How you can use it in your office</h2>
<p>The A40 is designed for small to medium meeting rooms. It can be wall-mounted beneath the display, used with a Yealink CTP25 touch panel, set up for BYOD, expanded with additional microphones, and rolled out consistently across multiple rooms.</p>
</div>
<div class="cta-card" style="margin:2rem 0">
<div>
<h2>See it in action</h2>
<p>Menzies Aviation</p>
<a class="text-link" href="/projects/menzies-aviation/">View project <span aria-hidden="true">&rarr;</span></a>
</div>
{pic("/assets/projects/menzies-aviation/card.jpg","A Menzies Aviation meeting room with a wall display","(max-width:800px) 92vw, 20rem",widths=(600,1000))}
</div>
<div class="cta-card">
<div><h2>Want the A40 in your meeting rooms?</h2>
<p>Talk to our team about the right setup for every room in your office.</p></div>
<div class="cta-actions">
<a class="btn btn-dark" href="/contact/">Talk to BMT</a>
<a class="btn btn-ghost" href="{TEL}">Call {PHONE}</a>
</div></div>
</div>
</main>
""" + FOOTER

    faqs = [
        ("01","Where is BMT located?",
         "<p>BMT is based at 1 Bastwick Street, London. We work with businesses across London and the wider UK on workplace technology projects, support and upgrades.</p>"),
        ("02","I don't know what technology my office needs. Can you still help?",
         "<p>Absolutely. You don't need to come to us with a list of products or technical specifications. Tell us what you're trying to make the space do, and we'll work out the technology.</p><p><a class='text-link' href='/room-builder/'>Try the Room Builder <span aria-hidden='true'>&rarr;</span></a></p>"),
        ("03","We're relocating or refurbishing. When should we involve BMT?",
         "<p>As early as possible. Bringing BMT into the conversation while your workplace is still being planned makes it easier to get the technology right first time.</p><p><a class='text-link' href='/contact/'>Talk to BMT about your project <span aria-hidden='true'>&rarr;</span></a></p>"),
        ("04","The camera or microphone in our meeting room isn't working",
         "<p>Try these quick fixes:</p><ol class='faq-steps'><li>Check the room system is powered on.</li><li>Confirm the display is on the correct input.</li><li>Make sure the camera and microphone aren't muted in the meeting app.</li><li>Check any privacy shutter on the camera is open.</li><li>If you use a cable or dock, reseat it firmly.</li></ol><p>Still nothing? Restart the room system once, then try the call again.</p><p><a class='text-link' href='/contact/?intent=support#contact-form'>Get Priority Tech Support <span aria-hidden='true'>&rarr;</span></a></p>"),
        ("05","The Wi-Fi is connected but the internet isn't working",
         "<p>Try these quick fixes:</p><ol class='faq-steps'><li>Toggle Wi-Fi off and on, or reconnect to the network.</li><li>Check whether other devices and other people are affected.</li><li>Forget the network and join it again.</li><li>Restart the device, then try a browser or a known site.</li></ol><p>One person affected? Start with the device. Whole office affected? Call BMT.</p>"),
        ("06","The screen says &ldquo;No Signal&rdquo;",
         "<p>Try these quick fixes:</p><ol class='faq-steps'><li>Confirm the display is switched on.</li><li>Check the correct HDMI or input is selected.</li><li>Reseat the cable at both the screen and the source.</li><li>Try a different cable or input if you have one.</li><li>Make sure the laptop or room system is awake and sharing to that display.</li></ol><p>Still seeing &lsquo;No Signal&rsquo;? Contact BMT and tell us which room it is in.</p>"),
    ]
    faq_html = []
    for n, q, a in faqs:
        faq_html.append(
            f'<div class="faq"><button type="button" aria-expanded="false"><span>{n} {q}</span><span class="chev" aria-hidden="true">&#9662;</span></button><div class="faq-body">{a}</div></div>'
        )
    pages["faqs"] = head(
        "FAQs | Business Movers Technology",
        "Answers to common questions about working with BMT, plus quick fixes for meeting rooms, Wi-Fi and displays.",
        path="/faqs/", ld=[crumbs(("FAQs","/faqs/"))]
    ) + header("/faqs/") + f"""
<main id="main">
{page_head("FAQs")}
<div class="container section section-flush">
<div class="faq-list">{''.join(faq_html)}</div>
<div class="faq-foot">
<h2>Still stuck? Talk to a human.</h2>
<p>Tried the quick fixes and still need help? Call or email BMT; tell us what's happening and which room or office it is, and we'll take it from there.</p>
<p style="margin-top:1rem"><a class="btn btn-dark" href="/contact/?intent=support#contact-form">Get Priority Tech Support</a></p>
</div>
</div>
</main>
""" + FOOTER

    pages["contact"] = head(
        "Contact BMT | Talk to BMT",
        "Talk to Business Movers Technology about your next workplace technology project. Call 020 3909 8200 or send us a message through our contact form.",
        "assets/img/contact-hero.jpg","/contact/",
        [crumbs(("Contact Us","/contact/"))]
    ) + header("/contact/") + f"""
<main id="main">
{page_head("Talk to BMT","Call us or send a message. The form reaches the same team.")}
<div class="container contact-grid section" style="padding-top:0">
<div class="reveal">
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
</form>
</div>
<div class="reveal">
<h2>Contact details</h2>
<p><a href="{TEL}">{PHONE}</a></p>
<p><a href="/contact/#contact-form">Send a message via the form</a></p>
<p>{ADDR}</p>
{SOCIAL}
<div class="map"><iframe title="Map: 1 Bastwick Street, London EC1V 3NU" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q=1%20Bastwick%20Street%2C%20London%20EC1V%203NU&amp;z=16&amp;output=embed"></iframe></div>
<p style="margin-top:12px;font-size:14px"><a class="link" href="https://www.google.com/maps/search/?api=1&amp;query=1+Bastwick+Street+London+EC1V+3NU" target="_blank" rel="noopener">Open in Google Maps &rarr;</a></p>
</div>
</div>
</main>
""" + FOOTER

    pages["privacy-policy"] = head(
        "Privacy Policy | Business Movers Technology",
        "How Business Movers Technology collects, uses and protects your personal data, and how to exercise your rights under UK data protection law.",
        path="/privacy-policy/", ld=[crumbs(("Privacy Policy","/privacy-policy/"))]
    ) + header("/privacy-policy/") + f"""
<main id="main">
{page_head("Privacy Policy")}
<div class="container section section-flush"><div class="legal">
<h2>Who we are</h2><p>This website is operated by Business Movers Technology ("BMT", "we", "us").</p>
<ul><li>Trading address: {ADDR}.</li><li>We are the data controller for the personal data described in this policy.</li></ul>
<h2>What we collect</h2><ul><li><strong>Enquiries:</strong> details you give us through our contact form, by email or by phone, such as your name, email address, phone number, company and message.</li><li><strong>Website usage:</strong> technical data such as IP address and browser type, which our website host and the third-party services described under Cookies below process when you visit.</li><li><strong>Analytics:</strong> if you accept analytics cookies, Google Analytics collects information about how you use our website, such as the pages you view, how you arrived, your approximate location, and your device and browser. See Cookies below.</li></ul>
<h2>How and why we use it</h2><ul><li>To respond to your enquiry and provide quotes or consultations. Lawful basis: our legitimate interests, or steps taken at your request before entering into a contract.</li><li>To deliver and support services we have agreed to provide. Lawful basis: contract.</li><li>To run, secure and improve our website. Lawful basis: legitimate interests.</li><li>To understand how visitors find and use our website, using Google Analytics, only if you accept analytics cookies. Lawful basis: consent.</li><li>To send occasional updates, only where you have opted in. You can unsubscribe at any time. Lawful basis: consent.</li></ul>
<h2>Sharing</h2><ul><li>We do not sell your personal data.</li><li>We share it only with service providers who help us operate, such as our website host, our contact form provider, our email and IT providers, and Google (for website analytics, only if you accept analytics cookies), and only where necessary.</li><li>We may also share it where the law requires us to.</li><li>Some providers may process data outside the UK. Where they do, we rely on appropriate safeguards, such as the UK International Data Transfer Agreement or adequacy regulations.</li></ul>
<h2>How long we keep it</h2><p>We keep enquiry data only for as long as we need it to deal with your enquiry, and client records for as long as required for contractual, tax and legal purposes. Google Analytics data is kept for 14 months and then deleted automatically.</p>
<h2>Your rights</h2><p>Under UK data protection law you have the right to:</p><ul><li>access your personal data</li><li>correct or erase it</li><li>restrict or object to its processing</li><li>data portability</li><li>withdraw your consent at any time</li></ul>
<p>To exercise any of these rights, please contact us using the details below.</p>
<h2 id="cookies">Cookies</h2><ul><li><strong>Analytics cookies (only with your consent):</strong> we use Google Analytics 4 to understand how visitors find and use our website: the pages viewed, how visitors arrived (for example from a search engine or another website), approximate location (such as country or city) and device and browser type. Google acts as our processor.</li>
<li>These cookies are set only if you select Accept in our cookie banner. Before you choose, or if you select Reject, no analytics cookies are set on your device and Google Analytics receives only basic signals without cookies or identifiers.</li>
<li>The analytics cookies are <strong>_ga</strong>, which distinguishes visitors, and <strong>_ga_*</strong>, which keeps track of a visit (session). They expire after up to 2 years. Google Analytics data is kept for 14 months.</li>
<li>We do not use advertising or marketing cookies. Google Analytics advertising features, including Google signals and ad personalisation, are turned off.</li>
<li>We remember your choice in your browser's local storage (bmt_consent), so we don't ask you again on every page. You can change it at any time with the <button type="button" class="cookie-settings link">Cookie settings</button> link at the bottom of every page.</li><li>If you send us a message through our contact form, we store only the times it was sent in your browser's local storage (bmt_form_sent) for 24 hours, to limit spam. It contains no personal details.</li><li>The map on our contact page is embedded from Google Maps, which may collect technical data, such as your IP address, under Google's own privacy policy. Our web fonts are hosted on this website, so no font requests go to third parties.</li><li>You can manage cookies through your browser settings.</li></ul>
<h2>Contact</h2><p>Questions about this policy, or requests to exercise your rights, can be sent through our <a class="link" href="/contact/">contact form</a> or by calling <a class="link" href="{TEL}">{PHONE}</a>.</p>
</div></div>
</main>
""" + FOOTER

    pages["accessibility-statement"] = head(
        "Accessibility Statement | Business Movers Technology",
        "Our commitment to making the Business Movers Technology website accessible to everyone, and how to contact us if you have difficulty.",
        path="/accessibility-statement/", ld=[crumbs(("Accessibility Statement","/accessibility-statement/"))]
    ) + header("/accessibility-statement/") + f"""
<main id="main">
{page_head("Accessibility Statement")}
<div class="container section section-flush"><div class="legal">
<p>Business Movers Technology is committed to making this website accessible to as many people as possible, including people who use assistive technologies.</p>
<h2>Conformance</h2><p>We aim to conform to the Web Content Accessibility Guidelines (WCAG) 2.2 at Level AA.</p>
<h2>What we have done</h2><ul><li>A logical heading structure and skip link so content can be reached by keyboard and screen reader.</li><li>Text that can be resized and a layout that adapts to different screen sizes.</li><li>Visible focus styles, and form fields with associated labels and error messages.</li><li>Alternative text on informative images. Decorative images are hidden from assistive technology.</li></ul>
<h2>Known limitations</h2><ul><li>Some project photography and embedded content, such as maps and videos, may not be fully accessible.</li><li>We are working to fix these.</li></ul>
<h2>Feedback and contact</h2><p>If you have difficulty using any part of this website, or need information in a different format, please contact us:</p>
<ul><li><strong>Email:</strong> <a class="link" href="/contact/">via our contact page</a></li><li><strong>Phone:</strong> <a class="link" href="{TEL}">{PHONE}</a></li></ul>
</div></div>
</main>
""" + FOOTER

    pages_404 = head("Page not found | Business Movers Technology","The page you were looking for could not be found.",path="/").replace(
        '<link rel="canonical" href="'+SITE+'/">','<meta name="robots" content="noindex">'
    ).replace('<meta property="og:url" content="'+SITE+'/">','') + header("") + f"""
<main id="main"><div class="container page-head">
<h1>Page not found</h1>
<p>Sorry, we couldn&rsquo;t find that page. It may have moved when we updated our website.</p>
<p class="cta-actions" style="justify-content:center;margin-top:1.2rem">
<a class="btn btn-dark" href="/">Home</a>
<a class="btn btn-ghost" href="/services/">Services</a>
<a class="btn btn-ghost" href="/projects/">Projects</a>
<a class="btn btn-ghost" href="/contact/">Contact</a>
</p>
</div></main>
""" + FOOTER

    return pages, pages_404
