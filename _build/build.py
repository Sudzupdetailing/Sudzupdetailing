#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sudz Up Detailing — static site generator.

Emits plain HTML into the repo root. No build step is required to deploy:
GitHub Pages serves the committed output directly. Re-run this script after
editing content in _build/*.py, then commit the result.

    python3 _build/build.py
"""
import os, sys, json, html, datetime, shutil, re, math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from cities import CITIES
from services import SERVICES
from guides import GUIDES
from service_cities import SERVICE_CITIES
from commercial import COMMERCIAL
from vehicles import VEHICLES, SITUATIONS
from makes import MAKES

# (slug, width, height, native_width, caption/alt, short label, category)
GALLERY_PHOTOS = [
    ("interior-dash", 1125, 844, 1125, "Dashboard and center console after an interior auto detail in Hartford, WI", "Interior Detail", "after"),
    ("interior-seats-front", 1125, 844, 1125, "Front seats cleaned and conditioned by Sudz Up Detailing in Hartford, WI", "Front Seats", "after"),
    ("interior-seats-rear", 1125, 844, 1125, "Rear seats vacuumed and shampooed during a Hartford, WI auto detail", "Rear Seats", "after"),
    ("interior-rear-angle", 1126, 1500, 1126, "Rear interior cargo area detailed by Sudz Up Detailing, Hartford WI", "Interior Clean", "after"),
    ("interior-before", 1125, 1500, 1125, "Dusty dashboard and steering column before an interior auto detail by Sudz Up Detailing, Hartford WI", "Before", "before"),
    ("minivan-dash-front", 1125, 844, 1125, "Chrysler minivan dashboard and steering wheel after a full interior detail in Hartford, WI", "Dash & Console", "after"),
    ("minivan-front-interior", 1125, 844, 1125, "Front seats and dashboard cleaned during a Sudz Up Detailing interior service in Hartford, WI", "Front Interior", "after"),
    ("minivan-passenger-seat", 1125, 844, 1125, "Front passenger seat and door detailed by Sudz Up Detailing, Hartford WI", "Passenger Seat", "after"),
    ("minivan-driver-door", 1125, 844, 1125, "Driver's door panel and dashboard cleaned during a Hartford, WI auto detail", "Driver Area", "after"),
    ("minivan-third-row", 1125, 844, 1125, "Third row seating detailed in a Chrysler minivan, Hartford WI", "Third Row Seats", "after"),
    ("minivan-thirdrow-floor", 1125, 844, 1125, "Third row seats and cargo floor cleaned by Sudz Up Detailing, Hartford WI", "Rear Cabin", "after"),
    ("minivan-cargo-floor", 1125, 844, 1125, "Rear cargo floor vacuumed and detailed, Hartford WI auto detailing", "Cargo Floor", "after"),
    ("truck-driver-area", 1125, 844, 1125, "Truck driver area and dashboard after a full interior detail in Hartford, WI", "Driver Area", "after"),
    ("truck-front-interior", 1125, 844, 1125, "Front cab interior with leather seats and console detailed by Sudz Up Detailing, Hartford WI", "Front Cab", "after"),
    ("truck-driver-door", 1125, 1500, 1125, "Driver door panel cleaned and conditioned during a Hartford, WI truck detail", "Driver Door", "after"),
    ("truck-passenger-door", 1125, 1500, 1125, "Passenger door panel detailed by Sudz Up Detailing in Hartford, WI", "Passenger Door", "after"),
    ("truck-rear-seats", 1125, 1500, 1125, "Rear cab seating and floor cleaned during a truck detail in Hartford, WI", "Rear Cab", "after"),
    ("sedan-driver-area", 1125, 1500, 1125, "Driver area of an older luxury sedan cleaned by Sudz Up Detailing in Hartford, WI", "Driver Area", "after"),
    ("sedan-front-interior", 1125, 1500, 1125, "Front seats and console of a high-mileage sedan after an interior detail, Hartford WI", "Front Interior", "after"),
    ("sedan-rear-seats", 1125, 1500, 1125, "Rear leather seating cleaned and conditioned on an older sedan, Hartford WI auto detailing", "Rear Seats", "after"),
    ("sedan-seats-folded", 1125, 1500, 1125, "Seats and cabin of an aged luxury sedan detailed by Sudz Up Detailing, Hartford WI", "Cabin Detail", "after"),
    ("sedan-rear-floor", 1125, 1500, 1125, "Rear floor carpet shampooed and extracted during a Hartford, WI interior detail", "Rear Floor", "after"),
    ("f250-driver-floor-before", 1125, 844, 1125, "Driver footwell of a Ford F-250 before detailing, debris across the floor mat, Hartford WI", "Driver Floor", "before"),
    ("f250-rear-floor-before", 1125, 1500, 1125, "Rear floor of a Ford F-250 before detailing, dirt and grit on the liner, Hartford WI", "Rear Floor", "before"),
    ("f250-driver-area", 1125, 1500, 1125, "Driver footwell of a Ford F-250 after a full interior detail in Hartford, WI", "Driver Area", "after"),
    ("f250-rear-cab", 1125, 1500, 1125, "Rear cab floor of a Ford F-250 cleaned and extracted, Hartford WI auto detailing", "Rear Cab", "after"),
    ("f250-rear-door", 1125, 844, 1125, "Rear door panel and cab of a Ford F-250 detailed by Sudz Up Detailing, Hartford WI", "Rear Door", "after"),
    ("f250-front-seats", 1125, 844, 1125, "Front seats of a Ford F-250 cleaned during a Hartford, WI interior detail", "Front Seats", "after"),
    ("f250-passenger-side", 1125, 844, 1125, "Passenger seat and sill of a Ford F-250 after detailing in Hartford, WI", "Passenger Side", "after"),
    ("f250-driver-door", 1125, 844, 1125, "Driver door panel of a Ford F-250 cleaned and conditioned, Hartford WI", "Driver Door", "after"),
    ("f250-passenger-interior", 1125, 1500, 1125, "Passenger side interior of a Ford F-250 after a full detail in Hartford, WI", "Front Cab", "after"),
    ("f250-dash", 1125, 844, 1125, "Dashboard and console of a Ford F-250 Super Duty detailed in Hartford, WI", "Dash & Console", "after"),
    ("f250-side-profile", 1125, 844, 1125, "Ford F-250 Super Duty washed and polished by Sudz Up Detailing, Hartford WI", "Side Profile", "after"),
    ("f250-side-passenger", 1125, 844, 1125, "Passenger side of a detailed Ford F-250 Super Duty in Hartford, WI", "Passenger View", "after"),
    ("f250-front", 1125, 844, 1125, "Front grille and chrome bumper of a Ford F-250 after an exterior detail, Hartford WI", "Front End", "after"),
    ("f250-front-angle", 1125, 844, 1125, "Front three-quarter view of a detailed Ford F-250 Super Duty, Hartford WI", "Front Angle", "after"),
    ("f250-rear-angle", 1125, 844, 1125, "Rear three-quarter view of a Ford F-250 FX4 after a full detail in Hartford, WI", "Rear Angle", "after"),
    ("f250-rear", 1125, 844, 1125, "Rear of a Ford F-250 Super Duty washed and polished, Hartford WI", "Rear End", "after"),
    ("f250-shop", 1125, 844, 1125, "Detailed Ford F-250 outside the Sudz Up Detailing shop in Hartford, WI", "At The Shop", "after"),
    ("sprinter-front-angle-before", 1125, 844, 1125, "Mercedes Sprinter before an exterior detail, road film and water spotting on the white paint, Hartford WI", "Front Angle", "before"),
    ("sprinter-rear-angle-before", 1125, 844, 1125, "Rear of a Mercedes Sprinter camper van before an exterior wash in Hartford, WI", "Rear Angle", "before"),
    ("sprinter-side-rear-before", 1125, 844, 1125, "Passenger side of a Mercedes Sprinter before detailing by Sudz Up Detailing, Hartford WI", "Passenger Side", "before"),
    ("sprinter-front-angle", 1125, 844, 1125, "Mercedes Sprinter camper van after a full exterior detail by Sudz Up Detailing in Hartford, WI", "Front Angle", "after"),
    ("sprinter-rear-angle", 1125, 844, 1125, "Rear of a Mercedes Sprinter washed and polished by Sudz Up Detailing, Hartford WI", "Rear Angle", "after"),
    ("sprinter-side-rear", 1125, 844, 1125, "Passenger side of a Mercedes Sprinter camper van after an exterior detail in Hartford, WI", "Passenger Side", "after"),
    ("challenger-front-wide", 1125, 844, 1125, "Black Dodge Challenger R/T with a glossy hood after a detail at the Sudz Up Detailing shop in Hartford, WI", "Front View", "after"),
    ("challenger-front-angle", 1125, 844, 1125, "Front three-quarter view of a detailed black Dodge Challenger R/T, Hartford WI", "Front Angle", "after"),
    ("challenger-rear-angle", 1125, 844, 1125, "Rear of a black Dodge Challenger R/T with mirror-like paint after detailing in Hartford, WI", "Rear Angle", "after"),
    ("challenger-rear-quarter", 1125, 844, 1125, "Driver-side rear quarter of a black Dodge Challenger R/T detailed by Sudz Up Detailing, Hartford WI", "Rear Quarter", "after"),
]

# (name, quote, short context label)
TESTIMONIALS = [
    # (display name, quote, context, source)
    ("Dustin F.",
     "Gio is a very solid guy and did a fantastic job, I don't think my car has ever been this clean before. "
     "I highly recommend him to anybody wanting a truly clean car.",
     "Full Detail", "Google"),
    ("Rich H.",
     "I came in with a vehicle that was very dirty, and smelled not the greatest. Sudz Up was able to do a full "
     "detail job with deodorizing, and it smells better than when I purchased the vehicle. 100% would recommend "
     "to my family and friends.",
     "Full Detail with Odor Removal", "Google"),
    ("Maggie R.",
     "Gio detailed the inside of my 16 year old van. Looked and smelled like new. He is a very accommodating "
     "young man who dealt with rescheduling and pick up issues when I had problems. I will definitely recommend "
     "and use his services again.",
     "Interior Detail \u2014 Family Van", "Google"),
    ("Makenna S.",
     "Went above and beyond!! Came into some problems nobody was expecting, ended up needing a new seat. They "
     "still got the job done AND helping us find a new seat. Amazing amazing work! So knowledgeable and friendly. "
     "100% recommend! Your car will be in good hands. The car came out sparkly clean and no more smell.",
     "Full Interior Detail", "Google"),
    ("Darryl D.",
     "Great quality and very affordable!",
     "Detail", "Google"),
    ("Facebook customer",
     "Work done very well and at a respectable time, would definitely recommend if you want your car looking nice.",
     "Detail", "Facebook"),
]

# (before slug, after slug, what the pair shows). Rendered as side-by-side
# comparisons above the gallery grid; both halves are then kept out of the
# grid so no photo appears twice on the page.
GALLERY_PAIRS = [
    ("f250-driver-floor-before", "f250-driver-area", "Driver footwell — Ford F-250"),
    ("f250-rear-floor-before", "f250-rear-cab", "Rear floor — Ford F-250"),
    ("sprinter-front-angle-before", "sprinter-front-angle", "Front — Mercedes Sprinter"),
    ("sprinter-rear-angle-before", "sprinter-rear-angle", "Rear — Mercedes Sprinter"),
    ("sprinter-side-rear-before", "sprinter-side-rear", "Passenger side — Mercedes Sprinter"),
]

# (id, name, description, iso8601 duration, width, height, short label)
GALLERY_VIDEOS = [
    ("02", "Full VIP Detail Walkthrough — Washington County, WI",
     "A walkthrough of the Sudz Up VIP Clean: complete interior detail plus an exterior hand wash, wheels and tires cleaned and a spray sealant applied.",
     "PT38S", 540, 960, "Full VIP detail walkthrough"),
    ("03", "Seat and Carpet Stain Removal — Hartford Auto Detailing",
     "Close-up of spot stain removal and carpet extraction during a Sudz Up Detailing interior service.",
     "PT20S", 540, 960, "Seat and carpet stain removal"),
    ("04", "Exterior Wash and Polish Finish — Sudz Up Detailing",
     "Exterior wash, polish and tire shine finish on a vehicle detailed by Sudz Up Detailing in Hartford, WI.",
     "PT10S", 1280, 720, "Exterior wash and polish finish"),
    ("05", "Ford F-250 Super Duty Walkaround — Hartford, WI",
     "A walkaround of a Ford F-250 Super Duty after a full detail by Sudz Up Detailing in Hartford, Wisconsin, showing the washed and polished exterior.",
     "PT33S", 540, 960, "F-250 walkaround"),
    ("06", "Interior and Exterior Detail on a Ford F-250 — Hartford, WI",
     "A Ford F-250 Super Duty being detailed by Sudz Up Detailing: the cleaned interior, then hand washing the exterior with a wash mitt.",
     "PT1M8S", 540, 960, "F-250 interior and wash"),
    ("07", "Black Dodge Challenger R/T Walkaround — Sudz Up Detailing",
     "A walkaround of a black Dodge Challenger R/T after a detail by Sudz Up Detailing of Hartford, Wisconsin, showing the glossy finish from front to rear.",
     "PT28S", 540, 960, "Challenger R/T walkaround"),
]

SITE  = "https://sudzupdetail.com"
BIZ   = "Sudz Up Detailing LLC"
TEL   = "414-286-1609"
TELE  = "+1-414-286-1609"
EMAIL = "gio@sudzupdetail.com"
GA_ID = "G-Y2P0H9F6FN"

# Endpoint the contact form POSTs to. The site is static, so this must be an
# external form service (Formspree, Web3Forms, etc.) or a serverless function.
# Until this is set the form renders in a disabled state with a notice, so we
# never show customers a form that silently drops their submission.
FORM_ENDPOINT = "https://formspree.io/f/xwlezbde"

# StrataCRM hosted booking page. Bookings and SMS consent are captured here so
# the opt-in record lives in the same system that sends the texts — which is
# what A2P 10DLC review expects.
BOOKING_URL = "https://stratacrm.app/book/ec7d33a1-e710-4a5f-bb78-be3114368c42"
ADDR  = "2948 WI-83"
CITY  = "Hartford"
REGION= "WI"
ZIP   = "53027"
LAT, LNG = 43.3219, -88.3762
TODAY = datetime.date.today().isoformat()
MEDIA_UPLOAD = "2026-06-25T03:10:29-04:00"

# Google Business Profile. Prefer the canonical maps.google.com/?cid=... or
# /maps/place/ URL over a share.google shortlink when you have it — sameAs
# should point at the profile itself rather than a redirector.
GBP_URL   = "https://share.google/0SJfiztvOn00D37ml"
FACEBOOK  = "https://www.facebook.com/profile.php?id=61581687561195"
INSTAGRAM = "https://www.instagram.com/sudzupdetailllc/"

# sameAs tells Google these profiles are the same entity as this site.
# Only add URLs verified by hand — a wrong one actively misleads the
# knowledge graph.
SAME_AS = [GBP_URL, FACEBOOK, INSTAGRAM]

# Verified storefront location, so the street address stays in the schema.
# HOURS is the single source of truth: it drives the LocalBusiness schema,
# the contact page and llms.txt. Edit here only, then rebuild.
# Format: (label, [days], opens, closes). Use None/None for a closed day —
# schema.org represents closed as opens == closes == "00:00".
# Verified against the Google Business Profile 2026-08-16.
HOURS = [("Monday – Friday",
          ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "08:00", "18:00"),
         ("Saturday – Sunday",
          ["Saturday", "Sunday"], None, None)]


def hours_schema():
    out = []
    for _, days, o, c in HOURS:
        if o is None:
            out.append({"@type": "OpeningHoursSpecification", "dayOfWeek": days,
                        "opens": "00:00", "closes": "00:00"})
        else:
            out.append({"@type": "OpeningHoursSpecification", "dayOfWeek": days,
                        "opens": o, "closes": c})
    return out


def _fmt(t):
    hh, mm = int(t[:2]), t[3:]
    ap = "am" if hh < 12 else "pm"
    hh = hh % 12 or 12
    return f"{hh}:{mm}{ap}" if mm != "00" else f"{hh}{ap}"


def hours_human():
    return "; ".join(f"{lbl} closed" if o is None else f"{lbl} {_fmt(o)}–{_fmt(c)}"
                     for lbl, _, o, c in HOURS)


def hours_llms():
    return "\n".join(f"- {lbl}: Closed" if o is None else f"- {lbl}: {_fmt(o)} - {_fmt(c)}"
                     for lbl, _, o, c in HOURS)

e = html.escape
PAGES = []   # (url_path, priority, changefreq, extra_xml)


# ────────────────────────────────────────────────────────────── schema helpers

def org_node():
    return {"@type": "Organization", "@id": f"{SITE}/#organization", "name": BIZ,
            "url": SITE + "/", "telephone": TELE, "email": EMAIL,
            "logo": {"@type": "ImageObject", "@id": f"{SITE}/#logo",
                     "url": f"{SITE}/img/opt/logo-512.png", "width": 512, "height": 512,
                     "caption": BIZ},
            "image": {"@id": f"{SITE}/#logo"}, "sameAs": SAME_AS}


def business_node(full=False):
    return {
        "@type": ["LocalBusiness", "AutoWash"], "@id": f"{SITE}/#business", "name": BIZ,
        "parentOrganization": {"@id": f"{SITE}/#organization"},
        "description": ("Professional interior and exterior auto detailing in Hartford, Wisconsin. "
                        "A shop at 2948 WI-83 in Hartford. Customers drive in from across "
                        "Washington, Waukesha, Ozaukee, Dodge, Fond du Lac and Milwaukee counties."),
        "url": SITE + "/", "telephone": TELE, "email": EMAIL,
        "image": {"@id": f"{SITE}/#logo"}, "logo": {"@id": f"{SITE}/#logo"},
        "address": {"@type": "PostalAddress", "streetAddress": ADDR, "addressLocality": CITY,
                    "addressRegion": REGION, "postalCode": ZIP, "addressCountry": "US"},
        "geo": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LNG},
        "hasMap": GBP_URL,
        "areaServed": ([{"@type": "City", "name": c["name"],
                         "containedInPlace": {"@type": "AdministrativeArea",
                                              "name": f'{c["county"]}, Wisconsin'}} for c in CITIES]
                       if full else
                       [{"@type": "AdministrativeArea", "name": n} for n in
                        ("Washington County, Wisconsin", "Waukesha County, Wisconsin", "Ozaukee County, Wisconsin",
                         "Dodge County, Wisconsin", "Fond du Lac County, Wisconsin", "Milwaukee County, Wisconsin")]),
        "serviceArea": {"@type": "GeoCircle",
                        "geoMidpoint": {"@type": "GeoCoordinates", "latitude": LAT, "longitude": LNG},
                        "geoRadius": "40000"},
        "priceRange": "$135-$325+", "currenciesAccepted": "USD",
        "paymentAccepted": "Cash, Credit Card, Debit Card",
        "openingHoursSpecification": hours_schema(),
        "knowsAbout": ["auto detailing", "interior car detailing", "exterior wash and polish",
                       "stain removal", "odor removal", "road salt corrosion", "vehicle cleaning"],
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Auto Detailing Services",
            "itemListElement": [
                {"@type": "Offer", "name": sv["name"],
                 **({"priceCurrency": "USD", "price": re.sub(r"[^0-9]", "", sv["price"])}
                    if re.search(r"\d", sv["price"]) else {}),
                 "availability": "https://schema.org/InStock",
                 "itemOffered": {"@type": "Service", "name": sv["name"], "serviceType": sv["name"],
                                 "url": f"{SITE}/services/{sv['slug']}/",
                                 "provider": {"@id": f"{SITE}/#business"}}}
                for sv in SERVICES if not sv.get("hidden") and not sv.get("disabled")]},
        "sameAs": SAME_AS}


def website_node():
    return {"@type": "WebSite", "@id": f"{SITE}/#website", "url": SITE + "/", "name": BIZ,
            "publisher": {"@id": f"{SITE}/#organization"}, "inLanguage": "en-US"}


def crumb_node(url, trail):
    return {"@type": "BreadcrumbList", "@id": f"{url}#breadcrumb",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n,
                                 "item": SITE + p} for i, (n, p) in enumerate(trail)]}


def faq_node(url, pairs):
    return {"@type": "FAQPage", "@id": f"{url}#faq", "isPartOf": {"@id": f"{url}#webpage"},
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}


# ────────────────────────────────────────────────────────────── html fragments

def _km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a["lat"], a["lng"], b["lat"], b["lng"]))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 6371 * 2 * math.asin(math.sqrt(h))

def nearest_cities(c, n=6):
    return sorted((x for x in CITIES if x["slug"] != c["slug"]), key=lambda x: _km(c, x))[:n]

def service_area_links(service_slug):
    """For a service page: link the cities that have a dedicated page for this service, plus the hub."""
    cmap = {c["slug"]: c for c in CITIES}
    links = [(cmap[x["city"]]["name"] + ", WI", f'/services/{service_slug}/{x["city"]}/')
             for x in SERVICE_CITIES if x["service"] == service_slug and x["city"] in cmap]
    return links + [("All areas", "/auto-detailing/")]


def nav_model():
    """Top-level nav: (label, hub, all-link label, children or None).
    Deliberately short. Deep linking happens in-content and in per-section
    related blocks, not in a sitewide mega-menu."""
    top_cities = ["hartford-wi", "west-bend-wi", "slinger-wi", "germantown-wi",
                  "richfield-wi", "jackson-wi", "menomonee-falls-wi", "oconomowoc-wi"]
    cmap = {c["slug"]: c for c in CITIES}
    featured_guides = ["wisconsin-car-care-by-month", "road-salt-and-your-car-wisconsin",
                       "cigarette-smoke-smell-removal", "what-causes-swirl-marks",
                       "ceramic-coating-vs-wax-vs-sealant", "why-a-cheap-detail-costs-more"]
    gmap = {g["slug"]: g for g in GUIDES}
    featured_services = ["full-detail", "interior-detailing", "exterior-detailing",
                         "ceramic-coating", "odor-removal", "truck-and-suv-detailing"]
    smap = {x["slug"]: x for x in SERVICES
            if not x.get("hidden") and not x.get("disabled")}
    # Vehicles, Commercial and Guides moved to the footer: they are landing
    # points for search traffic, not things a visitor navigates to.
    return [
        ("Services", "/services/", "All services",
         [(smap[k]["nav"], "/services/" + k + "/") for k in featured_services if k in smap]),
        ("Areas", "/auto-detailing/", "All areas",
         [(cmap[k]["name"] + ", WI", "/auto-detailing/" + k + "/") for k in top_cities[:6] if k in cmap]),
        ("Pricing", "/pricing/", None, None),
        ("Gallery", "/gallery/", None, None),
        ("Contact", "/contact/", None, None),
    ]


def nav(active=""):
    items = []
    for i, (label, hub, all_label, children) in enumerate(nav_model()):
        cur = ' aria-current="page"' if hub == active else ""
        if not children:
            items.append('    <li><a href="%s"%s>%s</a></li>' % (hub, cur, e(label)))
            continue
        mid = "navmenu%d" % i
        wide = " cols2" if len(children) > 6 else ""
        links = "".join('\n        <a href="%s">%s</a>' % (href, e(txt))
                        for txt, href in children)
        items.append(
            '    <li class="has-menu">\n'
            '      <button type="button" class="nav-top" aria-expanded="false"'
            ' aria-controls="%s"%s>%s</button>\n'
            '      <div class="nav-menu%s" id="%s">\n'
            '        <a href="%s" class="menu-all">%s</a>%s\n'
            '      </div>\n'
            '    </li>' % (mid, cur, e(label), wide, mid, hub, e(all_label), links))
    return (
        '<nav>\n'
        '  <a href="/" aria-label="%s home"><img src="/img/opt/logo-400.webp"'
        ' alt="%s — auto detailing in Hartford, Wisconsin" class="nav-logo"'
        ' width="400" height="400" fetchpriority="high" decoding="async" /></a>\n'
        '  <ul class="nav-links" id="navLinks">\n%s\n'
        '    <li><a href="/booking/" class="nav-cta">Book Now</a></li>\n'
        '  </ul>\n'
        '  <button class="nav-toggle" id="navToggle" aria-label="Open menu"'
        ' aria-expanded="false" aria-controls="navLinks">\n'
        '    <span></span><span></span><span></span>\n'
        '  </button>\n'
        '</nav>\n' % (e(BIZ), e(BIZ), chr(10).join(items)))


def crumbs_html(trail):
    out = ['<div class="crumbs"><nav aria-label="Breadcrumb"><ol>']
    for i, (n, p) in enumerate(trail):
        last = i == len(trail) - 1
        out.append(f'<li><span aria-current="page">{e(n)}</span></li>' if last
                   else f'<li><a href="{p}">{e(n)}</a></li>')
    out.append('</ol></nav></div>')
    return "".join(out)


def gallery_pairs_html():
    """Side-by-side before/after comparisons, shown above the main grid."""
    by_slug = {p[0]: p for p in GALLERY_PHOTOS}
    out = []
    for before, after, title in GALLERY_PAIRS:
        if before not in by_slug or after not in by_slug:
            continue
        halves = []
        for slug, tag in ((before, "Before"), (after, "After")):
            s, w, h, nat, cap, lbl, _cat = by_slug[slug]
            low = tag.lower()
            halves.append(
                '      <button type="button" class="ba-half" onclick="openLightbox('
                + "'/img/opt/" + s + "-" + str(nat) + ".jpg','" + e(cap) + "'"
                + ')" aria-label="Enlarge ' + low + ' photo: ' + e(title) + '">\n'
                '        <picture>\n'
                '          <source type="image/webp" sizes="(max-width:768px) 44vw, 30vw" srcset="'
                + f'/img/opt/{s}-480.webp 480w, /img/opt/{s}-800.webp 800w, /img/opt/{s}-{nat}.webp {nat}w' + '" />\n'
                '          <img src="' + f'/img/opt/{s}-800.jpg' + '" sizes="(max-width:768px) 44vw, 30vw" srcset="'
                + f'/img/opt/{s}-480.jpg 480w, /img/opt/{s}-800.jpg 800w, /img/opt/{s}-{nat}.jpg {nat}w'
                + '" alt="' + e(cap) + '" width="' + str(w) + '" height="' + str(h) + '" loading="lazy" decoding="async" />\n'
                '        </picture>\n'
                '        <span class="ba-tag ba-tag-' + low + '">' + tag + '</span>\n'
                '      </button>')
        out.append('    <figure class="ba-pair">\n' + "\n".join(halves)
                   + '\n      <figcaption class="ba-caption">' + e(title) + '</figcaption>\n    </figure>')
    if not out:
        return ""
    return ('<section id="before-after" aria-labelledby="ba-title">\n'
            '  <h2 id="ba-title" class="ba-title">Before &amp; After</h2>\n'
            '  <div class="ba-grid fade-up">\n' + "\n".join(out) + '\n  </div>\n</section>')


def gallery_photo_html(photos):
    return "\n".join(
        f'''    <button type="button" class="gallery-photo" data-category="{cat}" onclick="openLightbox('/img/opt/{s}-{nat}.jpg','{e(cap)}')" aria-label="Enlarge photo: {e(lbl)}">
      <picture>
        <source type="image/webp" sizes="(max-width:768px) 50vw, 25vw" srcset="/img/opt/{s}-480.webp 480w, /img/opt/{s}-800.webp 800w, /img/opt/{s}-{nat}.webp {nat}w" />
        <img src="/img/opt/{s}-800.jpg" sizes="(max-width:768px) 50vw, 25vw" srcset="/img/opt/{s}-480.jpg 480w, /img/opt/{s}-800.jpg 800w, /img/opt/{s}-{nat}.jpg {nat}w" alt="{e(cap)}" width="{w}" height="{h}" loading="lazy" decoding="async" />
      </picture>
      <span class="gallery-photo-label">{e(lbl)}</span>
    </button>''' for s, w, h, nat, cap, lbl, cat in photos)


def gallery_video_html(vids, id_prefix="vid"):
    return "\n".join(
        f'''    <div class="gallery-video" id="{id_prefix}{i}wrap">
      <video id="{id_prefix}{i}" src="/video/detail-{vid}.mp4" poster="/img/poster/detail-{vid}.jpg" width="{w}" height="{h}" playsinline preload="none" loop muted aria-label="{e(short)} — Sudz Up Detailing, Hartford WI"></video>
      <button type="button" class="video-play-hint" data-video="{id_prefix}{i}" data-title="{e(short)}" aria-pressed="false" aria-label="Play video: {e(short)}">
        <span class="play-icon">
          <svg class="ic-play" width="13" height="15" viewBox="0 0 13 15" fill="black" aria-hidden="true"><path d="M0 0l13 7.5L0 15z"/></svg>
          <svg class="ic-pause" width="12" height="14" viewBox="0 0 12 14" fill="black" aria-hidden="true"><rect x="0" y="0" width="4" height="14" rx="1"/><rect x="8" y="0" width="4" height="14" rx="1"/></svg>
        </span>
      </button>
      <span class="video-progress" aria-hidden="true"><i></i></span>
    </div>''' for i, (vid, _, _, _, w, h, short) in enumerate(vids, 1))


def lightbox_html():
    return '''<div class="lightbox" id="lightbox" onclick="closeLightbox(event)">
  <button class="lightbox-close" onclick="closeLightbox()" aria-label="Close image">&#x2715;</button>
  <img id="lightboxImg" src="" alt="" />
</div>'''


def booking_cta_html():
    """Booking form with an explicit, verifiable SMS opt-in.

    A2P 10DLC review needs a consent flow it can follow end to end from a
    public URL. So the checkbox lives here, on our own domain, unchecked by
    default, with the no-sale statement and direct links to both policies
    visible next to it — not behind a third-party widget.
    """
    return f'''<div class="consent-callout">
  <p class="consent-callout-title">We do not sell or share your number</p>
  <p>No mobile information will be shared with third parties or affiliates for marketing or promotional purposes. We do not sell, rent or trade mobile phone numbers.</p>
  <p class="consent-callout-links">
    <a href="/sms-terms/">SMS Terms</a>
    <a href="/sms-privacy-policy/">SMS Privacy Policy</a>
    <a href="/terms/">Terms &amp; Conditions</a>
  </p>
</div>

<form class="cform" id="bookingForm" action="{FORM_ENDPOINT}" method="POST" novalidate>
  <div class="cform-row">
    <label for="cf-name">Your name</label>
    <input type="text" id="cf-name" name="name" autocomplete="name" required />
  </div>
  <div class="cform-row">
    <label for="cf-phone">Mobile number</label>
    <input type="tel" id="cf-phone" name="phone" autocomplete="tel" required />
  </div>
  <div class="cform-row">
    <label for="cf-email">Email (optional)</label>
    <input type="email" id="cf-email" name="email" autocomplete="email" />
  </div>
  <div class="cform-row">
    <label for="cf-vehicle">Vehicle</label>
    <input type="text" id="cf-vehicle" name="vehicle" placeholder="Year, make, model" />
  </div>
  <div class="cform-row">
    <label for="cf-message">What do you need?</label>
    <textarea id="cf-message" name="message" placeholder="Condition, any specific stains or smells, and when you would like it done."></textarea>
  </div>

  <div class="cform-consent">
    <input type="checkbox" id="cf-sms" name="sms_consent" value="yes" />
    <label for="cf-sms"><strong>Text me about my booking.</strong> I agree to receive text messages from {e(BIZ)} about my appointment, quote and service updates at the mobile number provided. Consent is not a condition of purchase.</label>
  </div>

  <div class="cform-consent">
    <input type="checkbox" id="cf-promo" name="promo_consent" value="yes" />
    <label for="cf-promo"><strong>Send me occasional offers.</strong> I agree to receive promotional and marketing text messages from {e(BIZ)} at the mobile number provided.</label>
  </div>

  <p class="cform-fineprint">
    Message frequency varies. Message and data rates may apply. Reply STOP to opt out
    or HELP for help. Your number will not be sold or shared with third parties for
    marketing. See our <a href="/sms-terms/">SMS Terms</a>,
    <a href="/sms-privacy-policy/">SMS Privacy Policy</a> and
    <a href="/terms/">Terms &amp; Conditions</a>.
  </p>

  <div class="hp-field" aria-hidden="true">
    <label for="cf-website">Leave this field empty</label>
    <input type="text" id="cf-website" name="_gotcha" tabindex="-1" autocomplete="off" />
  </div>

  <button type="submit">Request A Quote</button>
  <p class="cform-status" id="cf-status" role="status" aria-live="polite"></p>
</form>

<div class="book-panel">
  <p class="book-panel-eyebrow">Or Book A Slot Directly</p>
  <p class="book-panel-body">Prefer to pick a time yourself? Choose a service and a slot below.</p>

  <!-- StrataCRM booking widget. The noscript/fallback link below is what shows
       if the script is blocked or fails, so this never becomes a dead end. -->
  <div data-strata-embed="{BOOKING_URL}"></div>
  <p class="book-panel-alt" id="book-fallback">
    Widget not loading? <a href="{BOOKING_URL}" rel="noopener">Open the booking page directly</a>,
    or <a href="tel:+14142861609">call {TEL}</a> / <a href="sms:+14142861609">send a text</a>.
  </p>
</div>


'''


def glance_html(pairs):
    cells = "".join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in pairs)
    return f'<dl class="glance">{cells}</dl>'


def prose_html(sections):
    out = []
    for headline, paras in sections:
        out.append(f'<h2>{e(headline)}</h2>')
        out.extend(f'<p>{p}</p>' for p in paras)
    return "\n".join(out)


def faq_html(pairs):
    items = "".join(
        f'''      <div class="faq-item">
        <button type="button" class="faq-q" aria-expanded="false" aria-controls="fa{i}" id="fq{i}">{e(q)}</button>
        <div class="faq-a" id="fa{i}" role="region" aria-labelledby="fq{i}">{e(a)}</div>
      </div>\n''' for i, (q, a) in enumerate(pairs, 1))
    return f'''<section id="faq" aria-labelledby="faq-title" class="prose">
  <h2 id="faq-title">Frequently asked questions</h2>
  <div class="faq-wrap">
{items}  </div>
</section>'''


def cta_html(heading, body):
    return f'''<section class="ctastrip">
  <h2>{e(heading)}</h2>
  <p>{e(body)}</p>
  <div class="contact-btns">
    <a href="tel:+14142861609" class="btn-contact btn-contact-call">Call &mdash; {TEL}</a>
    <a href="sms:+14142861609" class="btn-contact btn-contact-text">Text &mdash; {TEL}</a>
  </div>
</section>'''


def related_html(heading, links):
    lis = "".join(f'<li><a href="{p}">{e(n)}</a></li>' for n, p in links)
    return f'<section class="related"><h2>{e(heading)}</h2><ul>{lis}</ul></section>'


def _footer_nav():
    """Link columns for everything taken out of the top nav.

    This keeps every hub one click from any page, so removing the
    mega-menu costs no internal linking.
    """
    cmap = {c["slug"]: c for c in CITIES}
    # All eight cities that used to sit in the nav stay listed here. They are
    # local-search landing pages, and the footer is what keeps them linked
    # from every page once they are out of the top nav.
    city_keys = ["hartford-wi", "west-bend-wi", "slinger-wi", "germantown-wi",
                 "richfield-wi", "jackson-wi", "menomonee-falls-wi", "oconomowoc-wi"]
    cols = [
        ("Services",
         [(x["nav"], "/services/" + x["slug"] + "/") for x in SERVICES
          if not x.get("hidden") and not x.get("disabled")][:7]
         + [("All services", "/services/")]),
        ("Areas we serve",
         [(cmap[k]["name"] + ", WI", "/auto-detailing/" + k + "/")
          for k in city_keys if k in cmap]
         + [("All areas", "/auto-detailing/")]),
        # Dealer and fleet work is high-value B2B, so these keep site-wide links.
        ("Commercial",
         [(x["nav"], "/commercial/" + x["slug"] + "/") for x in COMMERCIAL
          if not x.get("disabled")]
         + [("All commercial", "/commercial/")]),
        ("More",
         [("Vehicle types", "/vehicles/"),
          ("By make", "/makes/"),
          ("By situation", "/situations/"),
          ("Care guides", "/guides/"),
          ("Reviews", "/reviews/"),
          ("About us", "/about/")]),
    ]
    out = []
    for heading, links in cols:
        items = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in links)
        out.append(f'<div class="footer-col"><h3>{e(heading)}</h3><ul>{items}</ul></div>')
    return '<nav class="footer-nav" aria-label="More pages">' + "".join(out) + '</nav>'


FOOTER = f'''<footer>
  <div class="footer-inner">
    <div>
      <img src="/img/opt/logo-400.webp" alt="{e(BIZ)}" class="footer-logo" width="400" height="400" loading="lazy" decoding="async" />
      <div class="footer-meta">Hartford, Wisconsin &middot; {TEL}</div>
    </div>
    <div>
      <address class="footer-meta" style="font-style:normal;margin-bottom:1rem;">
        <a href="tel:+14142861609">{TEL}</a><br />
        <a href="mailto:{EMAIL}">{EMAIL}</a><br />
        {ADDR}, {CITY}, {REGION} {ZIP}
      </address>
      <div class="footer-social">
        <a href="{FACEBOOK}" class="social-link" aria-label="Sudz Up Detailing on Facebook" rel="noopener">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/></svg>
        </a>
        <a href="{INSTAGRAM}" class="social-link" aria-label="Sudz Up Detailing on Instagram" rel="noopener">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/></svg>
        </a>
        <a href="{GBP_URL}" class="social-link" aria-label="Sudz Up Detailing on Google" rel="noopener">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 11v2.4h5.7c-.2 1.5-1.7 4.3-5.7 4.3-3.4 0-6.2-2.8-6.2-6.3S8.6 5.1 12 5.1c2 0 3.3.8 4 1.5l2.7-2.6C17 2.4 14.7 1.4 12 1.4 6.6 1.4 2.2 5.8 2.2 11.2S6.6 21 12 21c5.6 0 9.4-4 9.4-9.5 0-.6-.1-1.1-.2-1.5H12z"/></svg>
        </a>
      </div>
    </div>
  </div>
  {_footer_nav()}
  <div class="footer-copy">&copy; 2026 {e(BIZ)} &middot; Hartford, WI &middot; All rights reserved. &middot; <a href="/terms/">Terms &amp; Conditions</a> &middot; <a href="/sms-terms/">SMS Terms</a> &middot; <a href="/sms-privacy-policy/">SMS Privacy Policy</a></div>
</footer>
<script src="/assets/site.js" defer></script>
<script>
/* GA4, deferred. Analytics must never sit on the critical path: loading gtag
   in <head> costs real LCP on mobile. We load it on the first user interaction,
   or on idle, whichever comes first. Bounced sessions with zero interaction
   still fire via the idle path, so the data stays comparable. */
(function () {{
  var loaded = false;
  function loadGA() {{
    if (loaded) return;
    loaded = true;
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id={GA_ID}';
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () {{ window.dataLayer.push(arguments); }};
    gtag('js', new Date());
    gtag('config', '{GA_ID}');
  }}
  ['scroll', 'pointerdown', 'keydown', 'touchstart'].forEach(function (evt) {{
    window.addEventListener(evt, loadGA, {{ once: true, passive: true }});
  }});
  if ('requestIdleCallback' in window) {{
    requestIdleCallback(loadGA, {{ timeout: 5000 }});
  }} else {{
    setTimeout(loadGA, 3000);
  }}
}})();
</script>
</body>
</html>
'''


SUFFIX = " | Sudz Up"
TITLE_MAX = 60
META_MAX = 155

def norm_title(t):
    """Enforce SERP-safe title length without losing the primary keyword.
    Strategy: shorten the brand suffix; then drop a trailing subtitle after
    an em dash or colon; then drop a trailing ', WI' qualifier."""
    t = re.sub(r"\s*\|\s*Sudz Up Detailing( LLC)?\s*$", "", t).strip()
    t = re.sub(r"\s*\|\s*Sudz Up\s*$", "", t).strip()
    def fits(x): return len(x) + len(SUFFIX) <= TITLE_MAX
    if not fits(t):
        for sep in (" \u2014 ", ": "):
            if sep in t:
                head = t.split(sep, 1)[0].strip()
                if len(head) >= 20: t = head
                if fits(t): break
    if not fits(t):
        t2 = re.sub(r",?\s*WI\b", "", t).strip()
        if len(t2) >= 20: t = t2
    if not fits(t):
        t2 = t.replace("Interior Car Detailing", "Interior Detailing").replace("Auto Detailing for", "Detailing for").replace("Auto Detailing in", "Detailing in")
        t = t2
    if not fits(t):
        t = t.replace(" & ", " and ").replace(" in Hartford, WI", "").replace(" in Hartford", "").strip()
    if not fits(t):
        limit = TITLE_MAX - len(SUFFIX)
        t = t[:limit].rsplit(" ", 1)[0].rstrip(",:;-\u2014 ")
    return t + SUFFIX

def norm_meta(m):
    """Trim on sentence boundaries to stay under META_MAX; never mid-sentence."""
    if len(m) <= META_MAX: return m
    parts = re.split(r"(?<=[.!?])\s+", m.strip())
    out = ""
    for part in parts:
        cand = (out + " " + part).strip()
        if len(cand) > META_MAX: break
        out = cand
    return out if len(out) >= 80 else m[:META_MAX].rsplit(" ", 1)[0]


with open(os.path.join(ROOT, "assets", "site.css"), encoding="utf-8") as _f:
    SITE_CSS = re.sub(r"/\*.*?\*/", "", _f.read(), flags=re.S)
    SITE_CSS = re.sub(r"\s+", " ", SITE_CSS).replace("; }", "}").replace(": ", ":").replace(" {", "{").replace("{ ", "{").replace("; ", ";").strip()
    SITE_CSS = SITE_CSS.replace("{{", "{{{{").replace("}}", "}}}}")  # guard f-string braces

def page(path, title, meta, graph, body, active="", extra_head=""):
    """Write a page to <path>/index.html (or root index.html when path == '/')."""
    url = SITE + path
    title = norm_title(title)
    meta = norm_meta(meta)
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(meta)}" />
  <meta name="robots" content="index, follow, max-image-preview:large, max-video-preview:-1, max-snippet:-1" />
  <meta name="theme-color" content="#0A0A0A" />
  <meta name="author" content="{e(BIZ)}" />
  <meta name="geo.region" content="US-WI" />
  <meta name="geo.placename" content="Hartford, Wisconsin" />
  <meta name="geo.position" content="{LAT};{LNG}" />
  <meta name="ICBM" content="{LAT}, {LNG}" />
  <link rel="canonical" href="{url}" />
  <link rel="icon" href="/favicon.ico" sizes="any" />
  <link rel="icon" type="image/png" sizes="32x32" href="/img/opt/favicon-32.png" />
  <link rel="apple-touch-icon" href="/img/opt/apple-touch-icon.png" />
  <link rel="manifest" href="/site.webmanifest" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="{e(BIZ)}" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(meta)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{SITE}/img/opt/logo-512.png" />
  <meta property="og:image:width" content="512" />
  <meta property="og:image:height" content="512" />
  <meta property="og:locale" content="en_US" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{e(title)}" />
  <meta name="twitter:description" content="{e(meta)}" />
  <meta name="twitter:image" content="{SITE}/img/opt/logo-512.png" />
  <link rel="preload" href="/img/opt/logo-400.webp" as="image" type="image/webp" fetchpriority="high" />
  <link rel="preload" href="/assets/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="preload" href="/assets/fonts/barlow-condensed-latin-900-normal.woff2" as="font" type="font/woff2" crossorigin />
  <style>{SITE_CSS}</style>
{extra_head}  <script type="application/ld+json">
{json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)}
  </script>
</head>
<body>
{nav(active)}
<main id="main">
{body}
</main>
{FOOTER}'''
    outdir = ROOT if path == "/" else os.path.join(ROOT, path.strip("/"))
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "index.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    return url


# ────────────────────────────────────────────────────────────────────── builds

def build_home():
    _bn = business_node(full=True)
    path = "/"
    url = SITE + "/"
    # Videos are a teaser here too, same as the photos below: the full set
    # plays on /gallery/, so adding a clip does not grow the homepage.
    vids = GALLERY_VIDEOS[:3]
    # Homepage teaser stays a small curated set; the "Before" shot and the
    # rest of the after photos live on the dedicated /gallery/ page.
    home_teaser_slugs = ("interior-dash", "interior-seats-front", "interior-seats-rear", "interior-rear-angle")
    photos = [p for p in GALLERY_PHOTOS if p[0] in home_teaser_slugs]

    graph = [org_node(), business_node(full=True), website_node(),
             {"@type": "WebPage", "@id": f"{url}#webpage", "url": url,
              "name": f"Auto Detailing in Hartford, WI | {BIZ}",
              "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#business"},
              "primaryImageOfPage": {"@id": f"{SITE}/#logo"}, "inLanguage": "en-US",
              "breadcrumb": {"@id": f"{url}#breadcrumb"}},
             crumb_node(url, [("Home", "/")])]
    for vid, name, desc, dur, w, h, _ in vids:
        graph.append({"@type": "VideoObject", "@id": f"{SITE}/#video-{vid}", "name": name,
                      "description": desc, "thumbnailUrl": [f"{SITE}/img/poster/detail-{vid}.jpg"],
                      "uploadDate": MEDIA_UPLOAD, "duration": dur,
                      "contentUrl": f"{SITE}/video/detail-{vid}.mp4", "embedUrl": f"{SITE}/#gallery",
                      "width": w, "height": h, "isFamilyFriendly": True, "inLanguage": "en-US",
                      "publisher": {"@id": f"{SITE}/#organization"}, "about": {"@id": f"{SITE}/#business"},
                      "contentLocation": {"@type": "Place", "name": "Hartford, Wisconsin"}})
    for slug, w, h, nat, cap, _, _cat in photos:
        graph.append({"@type": "ImageObject", "@id": f"{SITE}/#img-{slug}",
                      "contentUrl": f"{SITE}/img/opt/{slug}-{nat}.jpg",
                      "url": f"{SITE}/img/opt/{slug}-{nat}.jpg", "width": w, "height": h,
                      "caption": cap, "creator": {"@id": f"{SITE}/#organization"},
                      "contentLocation": {"@type": "Place", "name": "Hartford, Wisconsin"}})
    home_faq = [
        ("How much does auto detailing cost in Hartford, WI?",
         "Both packages are priced by vehicle size. The Sudz Quick Clean, interior only, starts at $135 for sedans and coupes, $175 for small SUVs and mid-size trucks, and $225 for full-size trucks and three-row SUVs. The Sudz Up VIP Clean, interior and exterior, starts at $250, $285 and $325 across those same three sizes. Those are starting prices \u2014 condition can change them, and we quote before we start rather than at collection. Call or text 414-286-1609 for a no-obligation quote."),
        ("What is included in the VIP detail package?",
         "The Sudz Up VIP Clean includes an interior vacuum, vinyl/rubber/plastic treatment, spot stain removal, door jambs cleaned and windows cleaned, plus an exterior hand wash, wheels and tires cleaned, outside windows cleaned and a spray sealant applied. It does not include clay bar or iron removal, which are quoted separately."),
        ("What areas does Sudz Up Detailing serve?",
         "Sudz Up Detailing is a shop at 2948 WI-83 in Hartford, Wisconsin. Customers drive in from Hartford, Slinger, Richfield, West Bend, Jackson, Allenton, Germantown, Kewaskum, Colgate and Erin in Washington County, plus Rubicon and Neosho in Dodge County."),
        ("How long does an auto detail take?",
         "The Sudz Quick Clean typically takes about one to two hours. The Sudz Up VIP Clean is a full interior and exterior service and generally takes longer depending on vehicle size and condition."),
        ("Do you detail trucks and SUVs?",
         "Yes. Sudz Up Detailing details cars, trucks and SUVs, priced by size. Small SUVs and mid-size trucks start at $175 for the Sudz Quick Clean and $285 for the Sudz Up VIP Clean. Full-size trucks and three-row SUVs start at $225 and $325."),
        ("How do I book an auto detail with Sudz Up Detailing?",
         "Call or text 414-286-1609, or email gio@sudzupdetail.com to schedule your appointment and get a no-obligation quote."),
    ]
    graph.append(faq_node(url, home_faq))

    photo_html = gallery_photo_html(photos)
    video_html = gallery_video_html(vids)

    svc_cards = "\n".join(
        f'''  <a href="/services/{s["slug"]}/"><span class="card-eyebrow">{e(s["price"])}</span><h3>{e(s["name"])}</h3><p>{e(s["card"])}</p></a>'''
        for s in SERVICES)
    area_cells = "\n".join(
        f'      <a class="area-cell" href="/auto-detailing/{c["slug"]}/" style="text-decoration:none;">{e(c["name"])}, WI<span>{e(c["county"])}</span></a>'
        for c in CITIES)
    guide_cards = "\n".join(
        f'''  <a href="/guides/{g["slug"]}/"><span class="card-eyebrow">Guide</span><h3>{e(g["h1"])}</h3><p>{e(g["card"])}</p></a>'''
        for g in GUIDES[:3])

    body = f'''<section id="hero" aria-label="Hero">
  <div class="hero-left">
    <p class="hero-eyebrow">Hartford, Wisconsin &middot; Auto Detailing</p>
    <h1 class="hero-headline">Your Ride.<br><span class="accent">Spotless.</span></h1>
    <p class="hero-sub">Professional interior and exterior detailing that restores, protects and elevates every vehicle we touch. One shop on WI-83 in Hartford. Bring us the vehicle from anywhere in southeast Wisconsin.</p>
    <div class="hero-actions">
      <a href="/booking/" class="btn-primary">Book an Appointment</a>
      <a href="/pricing/" class="btn-ghost">View Pricing</a>
    </div>
    <div class="hero-stats">
      <div><div class="stat-num">2</div><div class="stat-label">Detail Packages</div></div>
      <div><div class="stat-num">$135</div><div class="stat-label">Starting Price</div></div>
      <div><div class="stat-num">12</div><div class="stat-label">Communities Served</div></div>
    </div>
  </div>
  <div class="hero-right" aria-hidden="true">
    <div class="hero-logo-wrap"><img src="/img/opt/logo-400.webp" alt="" width="400" height="400" loading="lazy" decoding="async" /></div>
  </div>
</section>

<section id="services" aria-labelledby="services-title">
  <div class="services-header fade-up">
    <p class="section-eyebrow">What We Do</p>
    <h2 class="section-title" id="services-title">Pick Your Package</h2>
  </div>
  <div class="cardgrid fade-up">
{svc_cards}
  </div>
  <p class="pricing-note">* Prices may vary based on vehicle condition and service requirements.</p>
</section>

<section id="gallery" aria-labelledby="gallery-title">
  <div class="gallery-header fade-up">
    <p class="section-eyebrow">Our Work</p>
    <h2 class="section-title" id="gallery-title">The Proof Is<br>In The Polish</h2>
  </div>
  <div class="gallery-photos fade-up">
{photo_html}
  </div>
  <div class="gallery-videos fade-up">
{video_html}
  </div>
  <p class="areas-note fade-up"><a href="/gallery/" style="color:var(--gold);text-decoration:none;">View full gallery &rarr;</a></p>
</section>

<section id="areas" aria-labelledby="areas-title">
  <div class="gallery-header fade-up">
    <p class="section-eyebrow">Service Area</p>
    <h2 class="section-title" id="areas-title">Customers Drive In From<br>Washington County</h2>
  </div>
  <div class="areas-grid fade-up">
{area_cells}
  </div>
  <p class="areas-note fade-up">Everything happens at 2948 WI-83 in Hartford. These are the places our customers drive in from, and each page explains what that town does to a vehicle. Not on the list? If you can get the car to Hartford, we can take it. Call or text {TEL}.</p>
</section>


{faq_html(home_faq)}

{cta_html("Ready To Book?", "Call or text for a no-obligation quote and we will schedule your detail. We take it from there.")}

<p class="areas-note" style="padding:2rem 1.25rem;">{ADDR}, {CITY}, {REGION} {ZIP} &middot; <a href="mailto:{EMAIL}" style="color:var(--gold);text-decoration:none;">{EMAIL}</a></p>

<div class="lightbox" id="lightbox" onclick="closeLightbox(event)">
  <button class="lightbox-close" onclick="closeLightbox()" aria-label="Close image">&#x2715;</button>
  <img id="lightboxImg" src="" alt="" />
</div>
'''
    page(path, f"Auto Detailing in Hartford, WI | {BIZ}",
         "Professional interior & exterior auto detailing in Hartford, WI. Interior from $135, full interior and exterior from $250, priced by vehicle size. One shop; customers drive in from six counties. Call or text 414-286-1609.",
         graph, body)
    PAGES.append(("/", "1.0", "monthly", home_media_xml(photos, vids)))


def iso_seconds(dur):
    """Seconds from an ISO-8601 duration like PT33S, PT1M8S or PT1H2M3S.

    The video sitemap wants a plain integer. Durations over a minute are
    normal, so this parses hours/minutes/seconds rather than assuming the
    seconds-only form.
    """
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", dur.strip())
    if not m:
        raise ValueError(f"unrecognised ISO-8601 duration: {dur!r}")
    h, mi, s = (int(x) if x else 0 for x in m.groups())
    total = h * 3600 + mi * 60 + s
    if total <= 0:
        raise ValueError(f"duration resolves to {total}s: {dur!r}")
    return total


def home_media_xml(photos, vids):
    img = "\n".join(f"""    <image:image>
      <image:loc>{SITE}/img/opt/{s}-{nat}.jpg</image:loc>
      <image:caption>{e(cap)}</image:caption>
    </image:image>""" for s, w, h, nat, cap, lbl, cat in photos)
    vid = "\n".join(f"""    <video:video>
      <video:thumbnail_loc>{SITE}/img/poster/detail-{v}.jpg</video:thumbnail_loc>
      <video:title>{e(name)}</video:title>
      <video:description>{e(desc)}</video:description>
      <video:content_loc>{SITE}/video/detail-{v}.mp4</video:content_loc>
      <video:duration>{iso_seconds(dur)}</video:duration>
      <video:family_friendly>yes</video:family_friendly>
      <video:live>no</video:live>
      <video:publication_date>{MEDIA_UPLOAD}</video:publication_date>
    </video:video>""" for v, name, desc, dur, w, h, short in vids)
    return img + "\n" + vid


def build_gallery():
    path, url = "/gallery/", SITE + "/gallery/"
    t = [("Home", "/"), ("Gallery", path)]
    # Paired photos render in the comparison block above, so keep them out
    # of the grid; every other "after" fills the grid as before.
    paired = {s for pair in GALLERY_PAIRS for s in pair[:2]}
    photos = [p for p in GALLERY_PHOTOS if p[6] == "after" and p[0] not in paired]
    vids = GALLERY_VIDEOS

    graph = [org_node(), business_node(), website_node(),
             {"@type": ["CollectionPage", "WebPage"], "@id": f"{url}#webpage", "url": url,
              "name": f"Photo & Video Gallery | {BIZ}",
              "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#business"},
              "inLanguage": "en-US", "breadcrumb": {"@id": f"{url}#breadcrumb"}},
             crumb_node(url, t)]
    for vid, name, desc, dur, w, h, _ in vids:
        graph.append({"@type": "VideoObject", "@id": f"{SITE}/#video-{vid}", "name": name,
                      "description": desc, "thumbnailUrl": [f"{SITE}/img/poster/detail-{vid}.jpg"],
                      "uploadDate": MEDIA_UPLOAD, "duration": dur,
                      "contentUrl": f"{SITE}/video/detail-{vid}.mp4", "embedUrl": f"{url}",
                      "width": w, "height": h, "isFamilyFriendly": True, "inLanguage": "en-US",
                      "publisher": {"@id": f"{SITE}/#organization"}, "about": {"@id": f"{SITE}/#business"},
                      "contentLocation": {"@type": "Place", "name": "Hartford, Wisconsin"}})
    for slug, w, h, nat, cap, _, _cat in photos:
        graph.append({"@type": "ImageObject", "@id": f"{SITE}/#img-{slug}",
                      "contentUrl": f"{SITE}/img/opt/{slug}-{nat}.jpg",
                      "url": f"{SITE}/img/opt/{slug}-{nat}.jpg", "width": w, "height": h,
                      "caption": cap, "creator": {"@id": f"{SITE}/#organization"},
                      "contentLocation": {"@type": "Place", "name": "Hartford, Wisconsin"}})

    photo_html = gallery_photo_html(photos)
    video_html = gallery_video_html(vids, id_prefix="gvid")

    body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">Our Work</p>
  <h1 class="section-title">Full Photo<br>&amp; Video Gallery</h1>
  <p class="page-lede">A closer look at real vehicles detailed at our shop in Hartford.</p>
</div>
{gallery_pairs_html()}
<section id="full-gallery" aria-label="Photo gallery">
  <div class="gallery-photos fade-up">
{photo_html}
  </div>
</section>
<section id="full-gallery-videos" aria-label="Video gallery">
  <div class="gallery-videos fade-up">
{video_html}
  </div>
</section>
{cta_html("Like What You See?", f"Call or text {TEL} for a no-obligation quote and we will schedule your detail.")}
{related_html("Our services", [(s["name"], f'/services/{s["slug"]}/') for s in SERVICES])}
{lightbox_html()}
'''
    page(path, f"Photo & Video Gallery | {BIZ}",
         "See real before-and-after auto detailing photos and videos from Sudz Up Detailing in Hartford, WI. Interior details, stain removal and exterior finishes.",
         graph, body, active=path)
    # The image sitemap lists every photo actually on the page, so the
    # before/after halves are included alongside the grid.
    by_slug = {p[0]: p for p in GALLERY_PHOTOS}
    pair_photos = [by_slug[s] for pr in GALLERY_PAIRS for s in pr[:2] if s in by_slug]
    PAGES.append((path, "0.8", "monthly", home_media_xml(pair_photos + photos, [])))


def build_testimonials():
    path, url = "/reviews/", SITE + "/reviews/"
    t = [("Home", "/"), ("Reviews", path)]
    graph = [org_node(), business_node(), website_node(),
             {"@type": ["CollectionPage", "WebPage"], "@id": f"{url}#webpage", "url": url,
              "name": f"Customer Reviews | {BIZ}",
              "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#business"},
              "inLanguage": "en-US", "breadcrumb": {"@id": f"{url}#breadcrumb"}},
             crumb_node(url, t)]
    # Review markup only: no aggregateRating on the business entity. Google treats
    # self-published ratings on a LocalBusiness as self-serving; stars in the SERP
    # come from the Google Business Profile, which is linked below.
    for i, (name, quote, context, source) in enumerate(TESTIMONIALS, 1):
        graph.append({"@type": "Review", "@id": f"{url}#review-{i}",
                      "itemReviewed": {"@id": f"{SITE}/#business"},
                      "author": {"@type": "Person", "name": name},
                      "reviewBody": quote, "inLanguage": "en-US"})
    cards = "\n".join(
        f'''    <div class="testimonial-card">
      <p class="testimonial-quote">{e(quote)}</p>
      <div class="testimonial-footer">
        <p class="testimonial-name">{e(name)}</p>
        <p class="testimonial-context">{e(context)} &middot; {e(source)}</p>
      </div>
    </div>''' for name, quote, context, source in TESTIMONIALS)
    body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">Customer Reviews</p>
  <h1 class="section-title">What Customers Say<br>After The Drive Home</h1>
  <p class="page-lede">Every review here is a real customer, quoted as they wrote it, from Google or Facebook. We would rather show six real ones than a hundred we could not stand behind.</p>
</div>
<section aria-label="Customer reviews">
  <div class="testimonial-grid fade-up">
{cards}
  </div>
</section>
<p class="callout-inline">Read them at the source, or leave one of your own: <a href="{SAME_AS[0]}" rel="noopener" target="_blank">Sudz Up Detailing on Google</a>.</p>
{cta_html("Ready For Results Like These?", f"Call or text {TEL}. One vehicle at a time, at 2948 WI-83 in Hartford.")}
{related_html("Our services", [(s["name"], f'/services/{s["slug"]}/') for s in SERVICES])}
'''
    page(path, f"Customer Reviews | {BIZ}",
         "Real Google and Facebook reviews from customers who drove to Sudz Up Detailing in Hartford, WI, quoted as written. No aggregated stars, just the reviews.",
         graph, body, active=path)
    PAGES.append((path, "0.7", "monthly", ""))


DISABLED_NOTICE = ("We are finalising our ceramic coating programme around the product lines we will carry, and we would rather "
                   "not price or book it until that is done. If you want to be first to know when it is available, call or text {TEL} "
                   "and we will take your details. In the meantime, the guides below explain what a coating does and does not do.")

def build_services():
    hub_url = SITE + "/services/"
    trail = [("Home", "/"), ("Services", "/services/")]
    # Services flagged hidden keep their own page (still built, still in the
    # sitemap, still reachable via related links) but get no card here.
    hub_services = [s for s in SERVICES if not s.get("hidden") and not s.get("disabled")]
    cards = "\n".join(
        f'''  <a href="/services/{s["slug"]}/"><span class="card-eyebrow">{e(s["price"])}</span><h3>{e(s["name"])}</h3><p>{e(s["card"])}</p></a>'''
        for s in hub_services)
    graph = [org_node(), business_node(), website_node(),
             {"@type": "CollectionPage", "@id": f"{hub_url}#webpage", "url": hub_url,
              "name": f"Auto Detailing Services | {BIZ}", "isPartOf": {"@id": f"{SITE}/#website"},
              "about": {"@id": f"{SITE}/#business"}, "inLanguage": "en-US",
              "breadcrumb": {"@id": f"{hub_url}#breadcrumb"}},
             crumb_node(hub_url, trail),
             {"@type": "ItemList", "@id": f"{hub_url}#list",
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": s["name"],
                                   "url": f'{SITE}/services/{s["slug"]}/'} for i, s in enumerate(hub_services)]}]
    body = f'''{crumbs_html(trail)}
<div class="page-head">
  <p class="section-eyebrow">Services</p>
  <h1 class="section-title">Auto Detailing Services</h1>
  <p class="page-lede">Two packages, no upsell ladder. Below is what each service actually involves, written out properly rather than reduced to a bullet list.</p>
</div>
<div class="cardgrid">
{cards}
</div>
{cta_html("Not Sure Which You Need?", "Describe the vehicle and we will tell you honestly. We would rather point you at the cheaper package than sell you the wrong one.")}
{related_html("Service area", [(c["name"] + ", WI", f'/auto-detailing/{c["slug"]}/') for c in CITIES])}
'''
    page("/services/", f"Auto Detailing Services in Hartford, WI | {BIZ}",
         "Interior detailing, exterior wash and polish, full details, stain and odor removal, truck and SUV detailing in Hartford, WI. From $135. Call 414-286-1609.",
         graph, body, active="/services/")
    PAGES.append(("/services/", "0.9", "monthly", ""))

    for s in SERVICES:
        if s.get("disabled"):
            p = f'/services/{s["slug"]}/'; url = SITE + p
            tr = [("Home", "/"), ("Services", "/services/"), (s["name"], p)]
            body = f'''{crumbs_html(tr)}
<div class="page-head">
  <p class="section-eyebrow">Not Currently Offered</p>
  <h1 class="section-title">{e(s["name"])}</h1>
  <p class="page-lede">{DISABLED_NOTICE.format(TEL=TEL)}</p>
</div>
{related_html("Read first", [("Coating vs wax vs sealant", "/guides/ceramic-coating-vs-wax-vs-sealant/"), ("What causes swirl marks", "/guides/what-causes-swirl-marks/"), ("Paint correction", "/services/paint-correction/"), ("Exterior detailing", "/services/exterior-detailing/")])}
{cta_html("Want To Know When It Launches?", f"Call or text {TEL} and we will take your details.")}
'''
            graph = [org_node(), business_node(), website_node(), crumb_node(url, tr)]
            page(p, f"{s['name']} \u2014 Not Currently Offered | {BIZ}", f"{s['name']} is not currently offered at Sudz Up Detailing while product lines are finalised. Call {TEL} to be notified.", graph, body, active="/services/", extra_head='  <meta name="robots" content="noindex,follow" />\n')
            continue
        p = f'/services/{s["slug"]}/'
        url = SITE + p
        t = [("Home", "/"), ("Services", "/services/"), (s["name"], p)]
        graph = [org_node(), business_node(), website_node(),
                 {"@type": "WebPage", "@id": f"{url}#webpage", "url": url, "name": s["title"],
                  "isPartOf": {"@id": f"{SITE}/#website"}, "inLanguage": "en-US",
                  "breadcrumb": {"@id": f"{url}#breadcrumb"}},
                 crumb_node(url, t),
                 {"@type": "Service", "@id": f"{url}#service", "name": s["name"],
                  "serviceType": s["name"], "url": url,
                  "provider": {"@id": f"{SITE}/#business"},
                  "areaServed": [{"@type": "City", "name": c["name"]} for c in CITIES],
                  "description": s["lede"],
                  "offers": {"@type": "Offer", "priceCurrency": "USD",
                             "availability": "https://schema.org/InStock",
                             "url": url}},
                 faq_node(url, s["faq"])]
        rel = [(x["name"], f'/services/{x["slug"]}/') for x in SERVICES if x["slug"] in s["related"]]
        body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">Service &middot; {e(s["price"])}</p>
  <h1 class="section-title">{e(s["h1"])}</h1>
  <p class="page-lede">{e(s["lede"])}</p>
</div>
<div class="prose"><div class="prose-col">
{glance_html(s["glance"])}
{prose_html(s["body"])}
</div></div>
{faq_html(s["faq"])}
{cta_html("Book This Service", f"Call or text {TEL} for a straight quote. No obligation, and we will tell you if you need less than you think.")}
{related_html("Related services", rel)}
{related_html("Where we do this work", service_area_links(s["slug"]))}
'''
        page(p, s["title"], s["meta"], graph, body, active="/services/")
        PAGES.append((p, "0.8", "monthly", ""))


def build_cities():
    hub = "/auto-detailing/"
    hub_url = SITE + hub
    trail = [("Home", "/"), ("Service Area", hub)]
    cards = "\n".join(
        f'''  <a href="/auto-detailing/{c["slug"]}/"><span class="card-eyebrow">{e(c["county"])}</span><h3>{e(c["name"])}, WI</h3><p>{e(c["lede"])}</p></a>'''
        for c in CITIES)
    graph = [org_node(), business_node(full=True), website_node(),
             {"@type": "CollectionPage", "@id": f"{hub_url}#webpage", "url": hub_url,
              "name": f"Service Area | {BIZ}", "isPartOf": {"@id": f"{SITE}/#website"},
              "about": {"@id": f"{SITE}/#business"}, "inLanguage": "en-US",
              "breadcrumb": {"@id": f"{hub_url}#breadcrumb"}},
             crumb_node(hub_url, trail),
             {"@type": "ItemList", "@id": f"{hub_url}#list",
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": f'{c["name"]}, WI',
                                   "url": f'{SITE}/auto-detailing/{c["slug"]}/'} for i, c in enumerate(CITIES)]}]
    body = f'''{crumbs_html(trail)}
<div class="page-head">
  <p class="section-eyebrow">Service Area</p>
  <h1 class="section-title">Where We Detail</h1>
  <p class="page-lede">Twelve communities across Washington and Dodge County. Each page below covers what we actually see in vehicles from that area &mdash; the roads, the seasons and the specific problems &mdash; rather than the same paragraph with the town name swapped.</p>
</div>
<div class="cardgrid">
{cards}
</div>
{cta_html("Outside The List?", f"Call or text {TEL}. If you are close we will say yes, and if you are too far we will tell you that instead of wasting your time.")}
{related_html("Our services", [(s["name"], f'/services/{s["slug"]}/') for s in SERVICES])}
'''
    page(hub, f"Auto Detailing Service Area | Washington County, WI | {BIZ}",
         "One detailing shop in Hartford, WI that customers drive to from Hartford, West Bend, Slinger, Germantown, Richfield, Jackson and more. Call or text 414-286-1609.",
         graph, body, active=hub)
    PAGES.append((hub, "0.9", "monthly", ""))

    for c in CITIES:
        p = f'/auto-detailing/{c["slug"]}/'
        url = SITE + p
        t = [("Home", "/"), ("Service Area", hub), (c["name"], p)]
        graph = [org_node(), business_node(), website_node(),
                 {"@type": "WebPage", "@id": f"{url}#webpage", "url": url, "name": c["title"],
                  "isPartOf": {"@id": f"{SITE}/#website"}, "inLanguage": "en-US",
                  "about": {"@id": f"{SITE}/#business"},
                  "breadcrumb": {"@id": f"{url}#breadcrumb"}},
                 crumb_node(url, t),
                 {"@type": "Service", "@id": f"{url}#service",
                  "name": f'Auto Detailing in {c["name"]}, WI', "serviceType": "Auto Detailing",
                  "url": url, "provider": {"@id": f"{SITE}/#business"},
                  "areaServed": {"@type": "City", "name": c["name"],
                                 "containedInPlace": {"@type": "AdministrativeArea",
                                                      "name": f'{c["county"]}, Wisconsin'}},
                  "description": c["lede"]},
                 {"@type": "Place", "@id": f"{url}#place", "name": f'{c["name"]}, Wisconsin',
                  "address": {"@type": "PostalAddress", "addressLocality": c["name"],
                              "addressRegion": "WI", "addressCountry": "US"},
                  "geo": {"@type": "GeoCoordinates", "latitude": c["lat"], "longitude": c["lng"]}},
                 faq_node(url, c["faq"])]
        others = [(x["name"] + ", WI", f'/auto-detailing/{x["slug"]}/') for x in CITIES if x["slug"] != c["slug"]]
        body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">{e(c["county"])} &middot; {e(c["drive"])}</p>
  <h1 class="section-title">{e(c["h1"])}</h1>
  <p class="page-lede">{e(c["lede"])}</p>
</div>
<div class="prose"><div class="prose-col">
{glance_html(c["glance"])}
{prose_html(c["body"])}
</div></div>
<p class="callout-inline">Interior from $135, full interior and exterior from $250, priced by vehicle size &mdash; <a href="/pricing/">full pricing here</a>. We quote before starting, not at collection.</p>
{faq_html(c["faq"])}
{cta_html(f'Driving In From {c["name"]}?', f"Call or text {TEL} for a no-obligation quote. We will give you a straight price and a realistic turnaround.")}
{related_html("Services we offer", [(s["name"], f'/services/{s["slug"]}/') for s in SERVICES])}
{related_html("Nearby areas", [(x["name"] + ", WI", f'/auto-detailing/{x["slug"]}/') for x in nearest_cities(c)] + [("All areas", "/auto-detailing/")])}
'''
        page(p, c["title"], c["meta"], graph, body, active=hub)
        PAGES.append((p, "0.8", "monthly", ""))


def build_guides():
    hub = "/guides/"
    hub_url = SITE + hub
    trail = [("Home", "/"), ("Guides", hub)]
    cards = "\n".join(
        f'''  <a href="/guides/{g["slug"]}/"><span class="card-eyebrow">Guide</span><h3>{e(g["h1"])}</h3><p>{e(g["card"])}</p></a>'''
        for g in GUIDES)
    graph = [org_node(), business_node(), website_node(),
             {"@type": "CollectionPage", "@id": f"{hub_url}#webpage", "url": hub_url,
              "name": f"Car Care Guides | {BIZ}", "isPartOf": {"@id": f"{SITE}/#website"},
              "inLanguage": "en-US", "breadcrumb": {"@id": f"{hub_url}#breadcrumb"}},
             crumb_node(hub_url, trail),
             {"@type": "ItemList", "@id": f"{hub_url}#list",
              "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": g["h1"],
                                   "url": f'{SITE}/guides/{g["slug"]}/'} for i, g in enumerate(GUIDES)]}]
    body = f'''{crumbs_html(trail)}
<div class="page-head">
  <p class="section-eyebrow">Owner Guides</p>
  <h1 class="section-title">Car Care Guides<br>For Wisconsin Drivers</h1>
  <p class="page-lede">Written to be useful whether or not you ever book with us. Salt, stains, timing, resale and pets &mdash; the things people actually ask about.</p>
</div>
<div class="cardgrid">
{cards}
</div>
{cta_html("Questions We Have Not Covered?", f"Call or text {TEL}. We are happy to give you a straight answer even if it means telling you that you do not need us.")}
'''
    page(hub, f"Car Care Guides for Wisconsin Drivers | {BIZ}",
         "Practical car care guides for Wisconsin drivers — road salt, stain removal, detailing frequency, resale prep and pet odor. From a Hartford, WI detailer.",
         graph, body, active=hub)
    PAGES.append((hub, "0.7", "monthly", ""))

    for g in GUIDES:
        p = f'/guides/{g["slug"]}/'
        url = SITE + p
        t = [("Home", "/"), ("Guides", hub), (g["h1"], p)]
        graph = [org_node(), business_node(), website_node(),
                 {"@type": ["Article", "WebPage"], "@id": f"{url}#webpage", "url": url,
                  "headline": g["h1"], "name": g["title"], "description": g["meta"],
                  "datePublished": g["date"], "dateModified": g["date"],
                  "author": {"@id": f"{SITE}/#organization"},
                  "publisher": {"@id": f"{SITE}/#organization"},
                  "isPartOf": {"@id": f"{SITE}/#website"}, "inLanguage": "en-US",
                  "image": f"{SITE}/img/opt/logo-512.png",
                  "about": {"@id": f"{SITE}/#business"},
                  "breadcrumb": {"@id": f"{url}#breadcrumb"}},
                 crumb_node(url, t),
                 faq_node(url, g["faq"])]
        _i = [x["slug"] for x in GUIDES].index(g["slug"])
        _ring = [GUIDES[(_i + k) % len(GUIDES)] for k in (1, 2, 3, -1, -2)]
        others = [(x["h1"], f'/guides/{x["slug"]}/') for x in _ring] + [("All guides", "/guides/")]
        body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">Owner Guide</p>
  <h1 class="section-title">{e(g["h1"])}</h1>
  <p class="page-lede">{e(g["lede"])}</p>
</div>
<div class="prose"><div class="prose-col">
{prose_html(g["body"])}
</div></div>
{faq_html(g["faq"])}
{cta_html("Want This Done Properly?", f"Call or text {TEL} for a no-obligation quote from a detailer who works in these conditions every week.")}
{related_html("More guides", others)}
{related_html("Our services", [(s["name"], f'/services/{s["slug"]}/') for s in SERVICES])}
'''
        page(p, g["title"], g["meta"], graph, body, active=hub)
        PAGES.append((p, "0.6", "yearly", ""))


def build_static_pages():
    # ── PRICING ────────────────────────────────────────────────
    p, url = "/pricing/", SITE + "/pricing/"
    t = [("Home", "/"), ("Pricing", p)]
    pricing_faq = [
        ("Is the price on the website the price I pay?", "For a vehicle in normal condition, yes. Where condition means more work, we tell you before starting rather than adjusting the figure at collection."),
        ("Why do SUVs and trucks cost more?", "More interior volume, extra footwells and rows, a larger cargo area, more glass and jambs, and more panel area outside. It reflects genuine additional time."),
        ("Do you charge extra for door jambs or interior glass?", "No. Both are included in every package. They are part of what makes a detail different from a car wash."),
        ("Do you offer ceramic coating?", "Yes. Ceramic coating starts at quoted per vehicle and includes decontamination and preparation assessed per vehicle. We do not offer paint protection film or window tinting."),
    ]
    graph = [org_node(), business_node(), website_node(),
             {"@type": "WebPage", "@id": f"{url}#webpage", "url": url, "name": f"Pricing | {BIZ}",
              "isPartOf": {"@id": f"{SITE}/#website"}, "about": {"@id": f"{SITE}/#business"},
              "inLanguage": "en-US", "breadcrumb": {"@id": f"{url}#breadcrumb"}},
             crumb_node(url, t), faq_node(url, pricing_faq)]
    body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">Pricing</p>
  <h1 class="section-title">Straight Pricing,<br>No Upsell Ladder</h1>
  <p class="page-lede">Two packages, priced by vehicle size. Every price below is the starting price for a vehicle in normal condition. Where condition means more work, we say so before we start, not at collection.</p>
</div>
<div class="prose"><div class="prose-col">
<table class="spec">
  <thead><tr><th>Package</th><th>Sedan&nbsp;/<br>Coupe</th><th>Small&nbsp;SUV&nbsp;/<br>Mid-size&nbsp;Truck</th><th>Full-size&nbsp;Truck&nbsp;/<br>3-row&nbsp;SUV</th></tr></thead>
  <tbody>
    <tr><td>Sudz Quick Clean<br><span style="color:var(--text);font-weight:400;font-size:.85rem;">Interior only</span></td><td>$135</td><td>$175</td><td>$225</td></tr>
    <tr><td>Sudz Up VIP Clean<br><span style="color:var(--text);font-weight:400;font-size:.85rem;">Interior + exterior</span></td><td>$250</td><td>$285</td><td>$325</td></tr>
  </tbody>
</table>

<h2>What is in each package</h2>
<h3>Sudz Quick Clean &mdash; from $135</h3>
<p>$135 sedans and coupes &middot; $175 small SUVs and mid-size trucks &middot; $225 full-size trucks and three-row SUVs.</p>
<ul>
  <li>Complete interior vacuum, including under seats, along rails and beneath floor mats</li>
  <li>Vinyl, rubber and plastic treatment across hard surfaces</li>
  <li>Spot stain removal on targeted marks</li>
  <li>Door jambs cleaned</li>
  <li>Windows cleaned inside and out</li>
</ul>
<h3>Sudz Up VIP Clean &mdash; from $250</h3>
<p>$250 sedans and coupes &middot; $285 small SUVs and mid-size trucks &middot; $325 full-size trucks and three-row SUVs.</p>
<ul>
  <li>Everything in the Sudz Quick Clean</li>
  <li>Exterior hand wash</li>
  <li>Wheels and tires cleaned</li>
  <li>Outside windows cleaned</li>
  <li>Spray sealant applied</li>
</ul>
<div class="callout">
  <span class="callout-label">Pricing disclaimer</span>
  <p>All prices listed are starting prices. Final pricing is subject to increase at the technician&rsquo;s discretion at the time of service, based on the vehicle&rsquo;s size, condition and the work required. Any increase will be discussed with you before work begins.</p>
</div>

<h2>What can change the price</h2>
<p>Detailing is labour, so anything that adds time adds cost. The honest list of what does that:</p>
<ul>
  <li><strong>Heavy pet hair.</strong> Hair has to be mechanically agitated out of fabric before it can be extracted. On a heavily furred vehicle this alone can take an hour.</li>
  <li><strong>Widespread staining.</strong> Spot removal is included. Full extraction across every surface is a different job.</li>
  <li><strong>Odour contamination.</strong> Locating a source in the carpet backing or seat foam and extracting it properly takes time, and needs drying afterwards.</li>
  <li><strong>Extreme soil.</strong> Work vehicles with compacted mud or agricultural material need staged removal.</li>
  <li><strong>Vehicles never previously detailed.</strong> A car done annually takes a fraction of the time of one that has never been done.</li>
</ul>

<div class="callout">
  <span class="callout-label">How we quote</span>
  <p>Describe the vehicle honestly when you call and you will get a real figure. If it turns out to be significantly rougher than described, we call you with a revised number <strong>before</strong> starting &mdash; not at collection. And if we do not think a detail will produce a result worth the money, we will tell you that instead of taking the booking.</p>
</div>
<div class="price-block">
<h3>Add-Ons &amp; Specialty</h3>
<ul>
  <li><strong>Engine bay cleaning &mdash; $50</strong> with any detail. Degreased, safely rinsed with electronics covered, dressed matte. <a href="/services/engine-bay-cleaning/">Details</a>.</li>
  <li><strong>Headlight restoration &mdash; from $135</strong> a pair. Wet-sanded, polished and UV-sealed so it lasts. <a href="/services/headlight-restoration/">Details</a>.</li>
  <li><strong>Odor removal, paint correction, interior protection &mdash; assessed and quoted per vehicle.</strong> The range on each is wide and a number given without seeing the car would be a guess.</li>
</ul>
</div>

<h2>What we do not offer</h2>
<p>We do not do paint protection film or window tinting. Those are legitimate services and there are shops in the area that do them well. We would rather do interior detailing, exterior wash and polish and ceramic coating properly than pad a price list with things we are not set up to deliver.</p>
</div></div>
{faq_html(pricing_faq)}
{cta_html("Get a Straight Quote", f"Call or text {TEL}. Describe the vehicle and you will get a real number, not a starting point.")}
{related_html("Our services", [(s["name"], f'/services/{s["slug"]}/') for s in SERVICES])}
'''
    page(p, f"Auto Detailing Prices in Hartford, WI | {BIZ}",
         "Auto detailing prices in Hartford, WI, by vehicle size. Interior from $135. Full interior and exterior from $250. No upsell ladder. Call 414-286-1609.",
         graph, body, active=p)
    PAGES.append((p, "0.9", "monthly", ""))

    # ── ABOUT ──────────────────────────────────────────────────
    p, url = "/about/", SITE + "/about/"
    t = [("Home", "/"), ("About", p)]
    graph = [org_node(), business_node(), website_node(),
             {"@type": ["AboutPage", "WebPage"], "@id": f"{url}#webpage", "url": url,
              "name": f"About | {BIZ}", "isPartOf": {"@id": f"{SITE}/#website"},
              "about": {"@id": f"{SITE}/#business"}, "inLanguage": "en-US",
              "breadcrumb": {"@id": f"{url}#breadcrumb"}},
             crumb_node(url, t)]
    body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">About Us</p>
  <h1 class="section-title">True Quality<br>Is In The Details</h1>
  <p class="page-lede">Sudz Up Detailing LLC is a detailing shop on WI-83 in Hartford, Wisconsin. Customers drive in from across Washington, Waukesha, Ozaukee, Dodge, Fond du Lac and Milwaukee county communities.</p>
</div>
<div class="prose"><div class="prose-col">
<h2>How we work</h2>
<p>We take pride in elevating the standard of vehicle care. Every service is designed to restore, protect and enhance a vehicle inside and out, with precision and a commitment to doing the job properly rather than quickly.</p>
<p>That means a few specific things in practice. We move seats to reach the rails. We lift floor mats and clean the carpet underneath. We clear seams and vents with compressed air before vacuuming, because a vacuum nozzle cannot generate airflow inside a narrow gap. We do door jambs and interior glass as standard, because those are what separate a detail from a wash.</p>

<h2>Two packages, deliberately</h2>
<p>We offer the Sudz Quick Clean and the Sudz Up VIP Clean. That is it. There is no five-tier ladder engineered to make the middle option look sensible, and no menu of add-ons quoted separately once your vehicle is already on the lot.</p>
<p>The reason is straightforward: most people asking for a detail want their interior properly cleaned and, sometimes, the outside brought back with it. Two packages cover that honestly.</p>

<h2>What we will tell you</h2>
<p>We will tell you if you need the cheaper package. We will tell you before starting if a vehicle needs more work than the quote covers, rather than presenting a different figure at collection. And we will tell you if we do not think a detail will produce a result worth the money on a particular vehicle.</p>
<p>We will also be honest about limits. Detailing does not repair. Cracked dash tops, torn fabric, sagging headliners, stone chips and failed clear coat are beyond it. Long-term cigarette odour can be substantially reduced but rarely eliminated. Anyone guaranteeing otherwise without seeing the vehicle is not being straight with you.</p>

<h2>Every vehicle treated right</h2>
<p>Cars, trucks and SUVs. Work vehicles, family vehicles and weekend vehicles. A truck that is your workplace for fifty hours a week is exactly where a clean cabin makes a daily difference, and it is usually carrying the most abrasive material of anything we see.</p>

<h2>Local to Hartford</h2>
<p>We are one shop at {ADDR} in Hartford. Customers drive in from {", ".join(c["name"] for c in CITIES[:-1])} and {CITIES[-1]["name"]}, and the vehicle comes to us every time. Everything on this site about road salt, brine, lake sand and gravel dust comes from working on vehicles in these conditions rather than from a template.</p>
</div></div>
{cta_html("Get In Touch", f"Call or text {TEL} for a no-obligation quote. Tell us the vehicle and what is bothering you about it.")}
{related_html("Where we work", [(x["name"] + ", WI", f'/auto-detailing/{x["slug"]}/') for x in nearest_cities(CITIES[[c["slug"] for c in CITIES].index("hartford-wi")], 8)] + [("All areas", "/auto-detailing/")])}
'''
    page(p, f"About {BIZ} | Auto Detailing in Hartford, WI",
         "About Sudz Up Detailing LLC, a detailing shop on WI-83 in Hartford, Wisconsin that customers drive to from six counties. Two packages, straight pricing, honest limits.",
         graph, body, active=p)
    PAGES.append((p, "0.6", "yearly", ""))

    # ── CONTACT ────────────────────────────────────────────────
    p, url = "/contact/", SITE + "/contact/"
    t = [("Home", "/"), ("Contact", p)]
    contact_faq = [
        ("How do I book?", "Call or text 414-286-1609, or email gio@sudzupdetail.com. A short call lets us ask about the vehicle's condition and give you an accurate quote and time."),
        ("What are your hours?", "The shop is open Monday to Friday, 8:00 AM to 6:00 PM, and closed Saturday and Sunday. Call or text 414-286-1609 before heading over so we can confirm we are ready for your vehicle."),
        ("What should I tell you when I call?", "Vehicle size, rough condition, and any specific issue — a spill you know about, a smell, whether pets travel in it, whether anyone smokes in it. That determines how much time we set aside."),
        ("Do I need to empty my car first?", "Please do. Removing personal belongings lets us work faster and means we are not making judgement calls about what matters to you."),
    ]
    graph = [org_node(), business_node(), website_node(),
             {"@type": ["ContactPage", "WebPage"], "@id": f"{url}#webpage", "url": url,
              "name": f"Contact | {BIZ}", "isPartOf": {"@id": f"{SITE}/#website"},
              "about": {"@id": f"{SITE}/#business"}, "inLanguage": "en-US",
              "breadcrumb": {"@id": f"{url}#breadcrumb"}},
             crumb_node(url, t), faq_node(url, contact_faq)]
    body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">Get In Touch</p>
  <h1 class="section-title">Ready To Book?</h1>
  <p class="page-lede">Call or text for a no-obligation quote and to schedule your detail. We will take it from there.</p>
</div>
<div class="prose"><div class="prose-col">
<div class="contact-btns" style="margin-bottom:2.5rem;">
  <a href="tel:+14142861609" class="btn-contact btn-contact-call">Call Us &mdash; {TEL}</a>
  <a href="sms:+14142861609" class="btn-contact btn-contact-text">Text Us &mdash; {TEL}</a>
</div>
{glance_html([("Phone / text", TEL), ("Email", EMAIL), ("Address", f"{ADDR}, {CITY} {ZIP}"), ("Hours", hours_human())])}

<h2>Request a quote</h2>
<p>Prefer to type it out? Use the <a href="/booking/">booking form</a> and we will get back to you. For the fastest answer, calling or texting is still quicker.</p>
</div></div>
<div class="prose"><div class="prose-col">

<h2>What to tell us</h2>
<p>A short call gets you a more accurate quote than any form would. The things worth mentioning:</p>
<ul>
  <li>Vehicle type &mdash; car, SUV, truck or van, and roughly how many seats</li>
  <li>Rough condition, honestly. There is no judgement and it is not a negotiation tactic; it determines how much time we set aside</li>
  <li>Any specific problem &mdash; a spill you know about, a smell, a stain you have already tried to treat</li>
  <li>Whether pets travel in the vehicle, and whether anyone smokes in it</li>
  <li>If you are selling, tell us when you plan to list, so we can sequence the detail before your photographs</li>
</ul>

<div class="callout">
  <span class="callout-label">Before you drop off</span>
  <p>Please take personal belongings out of the vehicle. It lets us work faster, and it means we are not deciding what is rubbish and what matters to you.</p>
</div>

<h2>Where we are</h2>
<p>{ADDR}, {CITY}, {REGION} {ZIP}. A few minutes from downtown Hartford in either direction. <a href="{GBP_URL}" rel="noopener">Find us on Google</a>.</p>
<p>Call or text before heading over so we can confirm we are on site and ready for your vehicle.</p>
</div></div>
{faq_html(contact_faq)}
{related_html("Where customers drive in from", [(c["name"] + ", WI", f'/auto-detailing/{c["slug"]}/') for c in CITIES])}
'''
    page(p, f"Contact {BIZ} | Book Auto Detailing in Hartford, WI",
         "Book auto detailing in Hartford, WI. Call or text 414-286-1609 for a no-obligation quote. Shop at 2948 WI-83, Hartford, WI 53027.",
         graph, body, active=p)
    PAGES.append((p, "0.9", "monthly", ""))

    # ── BOOKING ────────────────────────────────────────────────
    p, url = "/booking/", SITE + "/booking/"
    t = [("Home", "/"), ("Book", p)]
    graph = [org_node(), business_node(), website_node(),
             {"@type": "WebPage", "@id": f"{url}#webpage", "url": url,
              "name": f"Book Auto Detailing | {BIZ}", "isPartOf": {"@id": f"{SITE}/#website"},
              "about": {"@id": f"{SITE}/#business"}, "inLanguage": "en-US",
              "breadcrumb": {"@id": f"{url}#breadcrumb"}},
             crumb_node(url, t),
             {"@type": "ReserveAction", "@id": f"{url}#reserve",
              "name": "Book an auto detailing appointment",
              "target": {"@type": "EntryPoint", "urlTemplate": url,
                         "actionPlatform": ["https://schema.org/DesktopWebPlatform",
                                            "https://schema.org/MobileWebPlatform"]},
              "object": {"@id": f"{SITE}/#business"}}]
    body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">Book Your Detail</p>
  <h1 class="section-title">Request<br>A Quote</h1>
  <p class="page-lede">Tell us about your vehicle and we will get back to you with a quote and a time. Prefer to talk? Call or text {TEL} for the fastest answer.</p>
</div>
<div class="prose"><div class="prose-col">
<div class="contact-btns" style="margin-bottom:1.5rem;">
  <a href="tel:+14142861609" class="btn-contact btn-contact-call">Call Us &mdash; {TEL}</a>
  <a href="sms:+14142861609" class="btn-contact btn-contact-text">Text Us &mdash; {TEL}</a>
</div>
{booking_cta_html()}
</div></div>
<div class="prose"><div class="prose-col">
<h2>What happens next</h2>
<p>We read every request and reply with a quote and the times we have available. If your vehicle needs more work than the standard package covers we will say so up front, before you commit, rather than changing the figure when you collect.</p>

<h2>What to tell us</h2>
<ul>
  <li>Vehicle type &mdash; car, SUV, truck or van, and roughly how many seats</li>
  <li>Rough condition, honestly. It determines how much time we set aside, and there is no judgement in it</li>
  <li>Any specific problem &mdash; a spill, a smell, a stain you have already tried to treat</li>
  <li>Whether pets travel in the vehicle, and whether anyone smokes in it</li>
  <li>If you are selling, when you plan to list, so we can sequence the detail before your photographs</li>
</ul>

<div class="callout">
  <span class="callout-label">Before you drop off</span>
  <p>Please take personal belongings out of the vehicle. It lets us work faster, and it means we are not deciding what is rubbish and what matters to you.</p>
</div>
</div></div>
{related_html("Our services", [(s["name"], f'/services/{s["slug"]}/') for s in SERVICES])}
'''
    page(p, f"Book Auto Detailing in Hartford, WI | {BIZ}",
         "Book auto detailing in Hartford, WI. Request a no-obligation quote for interior and exterior detailing, or call or text 414-286-1609.",
         graph, body, active=p,
         # Booking widget script. Loaded only on this page rather than site-wide,
         # and deferred so it never blocks the critical path.
         extra_head='  <script src="https://stratacrm.app/embed.js" defer></script>\n')
    PAGES.append((p, "0.9", "monthly", ""))

    # ── TERMS AND CONDITIONS ───────────────────────────────────
    p, url = "/terms/", SITE + "/terms/"
    t = [("Home", "/"), ("Terms & Conditions", p)]
    graph = [org_node(), business_node(), website_node(),
             {"@type": "WebPage", "@id": f"{url}#webpage", "url": url,
              "name": f"Terms & Conditions | {BIZ}", "isPartOf": {"@id": f"{SITE}/#website"},
              "about": {"@id": f"{SITE}/#business"}, "inLanguage": "en-US",
              "breadcrumb": {"@id": f"{url}#breadcrumb"}},
             crumb_node(url, t)]
    body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">Legal</p>
  <h1 class="section-title">Terms &amp;<br>Conditions</h1>
  <p class="page-lede">The terms under which {BIZ} provides auto detailing services. Last updated {TODAY}.</p>
</div>
<div class="prose"><div class="prose-col">
<h2>Who we are</h2>
<p>{BIZ} is an auto detailing business located at {ADDR}, {CITY}, {REGION} {ZIP}. You can reach us at <a href="tel:+14142861609">{TEL}</a> or <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<p>By booking a service with us, or by using this website, you agree to these terms.</p>

<h2>Quotes and pricing</h2>
<p>Prices shown on this website are starting prices for each package and reflect typical vehicle condition. The quote we give you for your specific vehicle is the figure that applies.</p>
<p>If, on inspection, your vehicle needs more work than the quoted package covers, we will tell you before we start and give you the revised figure. You are free to decline at that point. We will not change the price at collection without having discussed it with you first.</p>

<h2>Booking and scheduling</h2>
<p>Bookings can be made by phone, text, email or through the form on our <a href="/booking/">booking page</a>. A booking is confirmed once we have replied to you with a time.</p>
<p>If you need to cancel or reschedule, contact us as early as you reasonably can so we can offer the slot to someone else.</p>

<h2>What detailing can and cannot do</h2>
<p>Detailing cleans, restores and protects. It does not repair. The following are outside what any detail can achieve, and we will say so rather than take your money for a result we cannot deliver:</p>
<ul>
<li>Cracked or split dashboard tops</li>
<li>Torn, burned or worn-through fabric and leather</li>
<li>Sagging or detached headliners</li>
<li>Stone chips, deep scratches and failed or peeling clear coat</li>
</ul>
<p>Long-term cigarette odour can usually be substantially reduced but rarely eliminated entirely. We will give you an honest assessment before starting.</p>

<h2>Your belongings</h2>
<p>Please remove all personal belongings from your vehicle before your appointment. This lets us work faster and means we are not making judgement calls about what is rubbish and what matters to you.</p>
<p>We are not responsible for personal items left in a vehicle, including money, electronics, documents, keys and items in glove boxes, consoles or boot spaces. Anything found is set aside and returned to you.</p>

<h2>Vehicle condition and pre-existing damage</h2>
<p>Vehicles are inspected before work begins. Pre-existing damage, wear, and mechanical or cosmetic faults are not caused by detailing and remain your responsibility.</p>
<p>Some conditions only become visible once dirt is removed &mdash; existing scratches, worn trim, previous poor-quality repairs, fading and stains that have permanently set into fabric. Revealing these is not the same as causing them.</p>
<p>If you believe we have caused damage, tell us before you leave, or contact us as soon as you notice it, so we can look at it while the facts are fresh.</p>

<h2>Payment</h2>
<p>We accept cash, credit card and debit card. Payment is due on completion, when you collect the vehicle, unless we have agreed otherwise with you in advance.</p>

<h2>Drop-off and collection</h2>
<p>Please call or text {TEL} before heading over so we can confirm we are on site and ready for your vehicle. Our hours are {hours_human()}.</p>
<p>Vehicles left with us outside of agreed times are left at your own risk.</p>

<h2>Photographs of your vehicle</h2>
<p>We photograph and film vehicles we work on, and may use those images on this website, on social media and in advertising. Images show vehicle interiors and exteriors. We do not publish number plates, personal documents or identifying personal details.</p>
<p>If you would prefer we did not photograph your vehicle, tell us when you book and we will not.</p>

<h2>Limitation of liability</h2>
<p>To the fullest extent permitted by Wisconsin law, our liability in connection with any service is limited to the amount you paid for that service. We are not liable for indirect or consequential losses, including loss of use of the vehicle.</p>
<p>Nothing in these terms limits any liability that cannot be limited under applicable law.</p>

<h2>This website</h2>
<p>The content, photographs and text on this website belong to {BIZ}. Information on the site is provided in good faith and is intended as general guidance rather than a guarantee of any particular outcome for a particular vehicle.</p>

<h2>Text messaging</h2>
<p>Our text messaging programme has its own terms, set out in our <a href="/sms-terms/">SMS Terms &amp; Conditions</a>. How we handle mobile numbers is covered in our <a href="/sms-privacy-policy/">SMS Privacy Policy</a>.</p>

<h2>Changes to these terms</h2>
<p>We may update these terms. The version published on this page at the time you book is the version that applies, and the date at the top shows when it last changed.</p>

<h2>Governing law</h2>
<p>These terms are governed by the laws of the State of Wisconsin.</p>

<h2>Questions</h2>
<p>Contact us at <a href="tel:+14142861609">{TEL}</a> or <a href="mailto:{EMAIL}">{EMAIL}</a>, or visit us at {ADDR}, {CITY}, {REGION} {ZIP}.</p>
</div></div>
{cta_html("Questions About These Terms?", f"Call or text {TEL}, or email {EMAIL} and we will get back to you.")}
'''
    page(p, f"Terms & Conditions | {BIZ}",
         "Terms and conditions for auto detailing services from Sudz Up Detailing LLC in Hartford, Wisconsin.",
         graph, body, active=p)
    PAGES.append((p, "0.3", "yearly", ""))

    # ── SMS TERMS & CONDITIONS (A2P) ───────────────────────────
    # Dedicated messaging-program terms. Carriers and A2P 10DLC review
    # generally want this as a distinct URL from the privacy policy.
    p, url = "/sms-terms/", SITE + "/sms-terms/"
    t = [("Home", "/"), ("SMS Terms & Conditions", p)]
    graph = [org_node(), business_node(), website_node(),
             {"@type": "WebPage", "@id": f"{url}#webpage", "url": url,
              "name": f"SMS Terms & Conditions | {BIZ}", "isPartOf": {"@id": f"{SITE}/#website"},
              "about": {"@id": f"{SITE}/#business"}, "inLanguage": "en-US",
              "breadcrumb": {"@id": f"{url}#breadcrumb"}},
             crumb_node(url, t)]
    body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">Legal</p>
  <h1 class="section-title">SMS Terms &amp;<br>Conditions</h1>
  <p class="page-lede">Terms for the {BIZ} text messaging program. Last updated {TODAY}.</p>
</div>
<div class="prose"><div class="prose-col">
<h2>1. Program description</h2>
<p>{BIZ} operates a text messaging program for customers and prospective customers in Hartford, Wisconsin and the surrounding area. By opting in, you agree to receive text messages from us at the mobile number you provided.</p>
<p>Messages relate to auto detailing services and fall into these categories:</p>
<ul>
<li><strong>Appointment messages</strong> &mdash; booking confirmations, reminders, and changes to a scheduled time.</li>
<li><strong>Service messages</strong> &mdash; quotes, questions about your vehicle, and notification that your vehicle is ready.</li>
<li><strong>Promotional messages</strong> &mdash; seasonal offers and availability. These are sent only to customers who have separately agreed to receive them.</li>
</ul>

<h2>2. How to opt in</h2>
<p>You can join the program by:</p>
<ul>
<li>Ticking the text message consent box on our <a href="/booking/">booking page</a>. The box is unticked by default.</li>
<li>Ticking the consent box when booking through our online booking system.</li>
<li>Giving us your mobile number in person, by phone or on a paper form and agreeing to be contacted by text.</li>
<li>Texting us first at {TEL}. This allows us to reply to that conversation. It does not by itself enrol you in promotional messages.</li>
</ul>
<p><strong>Consent to receive text messages is not a condition of purchasing any goods or services from us.</strong></p>

<h2>3. Message frequency</h2>
<p>Message frequency varies and depends on your interaction with us. Most customers receive only a small number of messages around a single booking. Promotional messages, where you have agreed to them, are infrequent.</p>

<h2>4. Cost</h2>
<p><strong>Message and data rates may apply.</strong> These are charged by your mobile carrier under your own plan, not by us. Check with your carrier if you are unsure of your rates.</p>

<h2>5. How to opt out &mdash; reply STOP</h2>
<p>You can cancel at any time by replying <strong>STOP</strong> to any message from us. You will receive a single confirmation that you have been unsubscribed, after which we will send you no further messages.</p>
<p>You may also opt out by calling {TEL} or emailing <a href="mailto:{EMAIL}">{EMAIL}</a> and asking to be removed. To rejoin, reply <strong>START</strong> or contact us and ask to be added back.</p>

<h2>6. How to get help &mdash; reply HELP</h2>
<p>Reply <strong>HELP</strong> to any message from us for assistance. You can also reach us directly:</p>
<ul>
<li>Phone or text: <a href="tel:+14142861609">{TEL}</a></li>
<li>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li>Address: {ADDR}, {CITY}, {REGION} {ZIP}</li>
</ul>

<h2>7. Carriers and delivery</h2>
<p>Delivery of messages is subject to effective transmission by your mobile carrier and is outside our control. <strong>Wireless carriers are not liable for delayed or undelivered messages.</strong> We cannot guarantee that every message will be delivered, and we are not liable for messages that are delayed or fail to arrive.</p>

<h2>8. Eligibility</h2>
<p>You must be at least 18 years old and the account holder of, or authorised to use, the mobile number you provide. If your mobile number changes or is reassigned, please tell us so we do not message someone who has not consented.</p>

<h2>9. Privacy and your number</h2>
<p><strong>No mobile information will be shared with third parties or affiliates for marketing or promotional purposes.</strong> Information sharing to subcontractors in support services, such as customer service, is permitted. All other use case categories exclude text messaging originator opt-in data and consent; this information will not be shared with any third parties.</p>
<p>We do not sell, rent or trade mobile phone numbers. Full detail is in our <a href="/sms-privacy-policy/">SMS Privacy Policy</a>.</p>

<h2>10. Changes to these terms</h2>
<p>We may update these terms. The version published on this page applies from the date shown at the top. Continuing to receive messages after a change means you accept the updated terms.</p>

<h2>11. Other terms</h2>
<p>These SMS terms sit alongside our general <a href="/terms/">Terms &amp; Conditions</a>, which cover our detailing services. Where the two differ on text messaging specifically, this page applies.</p>
<p>These terms are governed by the laws of the State of Wisconsin.</p>
</div></div>
{cta_html("Questions About Our Text Program?", f"Call or text {TEL}, or email {EMAIL} and we will get back to you.")}
'''
    page(p, f"SMS Terms & Conditions | {BIZ}",
         "Text messaging program terms for Sudz Up Detailing LLC: message types, frequency, rates, STOP and HELP instructions, and carrier liability.",
         graph, body, active=p)
    PAGES.append((p, "0.3", "yearly", ""))

    # ── SMS PRIVACY POLICY ─────────────────────────────────────────
    # Required for A2P 10DLC / Twilio campaign registration. Carriers
    # crawl this page, so it must stay publicly reachable and indexable.
    p, url = "/sms-privacy-policy/", SITE + "/sms-privacy-policy/"
    t = [("Home", "/"), ("SMS Privacy Policy", p)]
    graph = [org_node(), business_node(), website_node(),
             {"@type": "WebPage", "@id": f"{url}#webpage", "url": url,
              "name": f"SMS Privacy Policy | {BIZ}", "isPartOf": {"@id": f"{SITE}/#website"},
              "about": {"@id": f"{SITE}/#business"}, "inLanguage": "en-US",
              "breadcrumb": {"@id": f"{url}#breadcrumb"}},
             crumb_node(url, t)]
    body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">Legal</p>
  <h1 class="section-title">SMS Privacy<br>Policy</h1>
  <p class="page-lede">How {BIZ} handles mobile phone numbers and text messaging. Last updated {TODAY}.</p>
</div>
<div class="prose"><div class="prose-col">
<h2>No mobile information is shared or sold</h2>
<p><strong>No mobile information will be shared with third parties or affiliates for marketing or promotional purposes.</strong> Information sharing to subcontractors in support services, such as customer service, is permitted. All other use case categories exclude text messaging originator opt-in data and consent; this information will not be shared with any third parties.</p>
<p>We do not sell, rent or trade mobile phone numbers. Your number is used only to communicate with you about your vehicle and your service with us.</p>

<h2>How we get your consent</h2>
<p>We collect consent to text you in one of the following ways:</p>
<ul>
<li>You text us first at {TEL}, or give us your mobile number verbally and agree to be contacted by text.</li>
<li>You tick the text-message consent box when booking online through our <a href="/booking/">booking page</a>. The box is optional and is never a condition of booking. Promotional messages are agreed to separately.</li>
<li>You provide your number and agree to text contact on a paper form or in person at our shop at {ADDR}, {CITY}, {REGION} {ZIP}.</li>
</ul>
<p>Consent to receive text messages is never a condition of purchasing any service from us. Consent is not shared with anyone else and is used only for the messages described below.</p>

<h2>What we send</h2>
<ul>
<li><strong>Appointment confirmations and reminders</strong> &mdash; confirming your booking, the time and the vehicle.</li>
<li><strong>Quotes and service updates</strong> &mdash; pricing, questions about the work, and letting you know when your vehicle is ready.</li>
<li><strong>Occasional promotions</strong> &mdash; seasonal offers or availability, sent only to customers who have given consent for promotional messages.</li>
</ul>

<h2>Message frequency</h2>
<p>Message frequency varies and depends on your interaction with us. Most customers receive only a handful of messages around a single booking. Promotional messages are infrequent and are not sent more than a few times per year.</p>

<h2>Cost</h2>
<p>Message and data rates may apply. These are charged by your mobile carrier, not by us. Contact your carrier for details of your plan.</p>

<h2>How to stop messages</h2>
<p>You can opt out at any time by replying <strong>STOP</strong> to any message from us. You will receive a single confirmation that you have been unsubscribed, and we will not send you any further texts unless you opt back in. You can also ask us directly by calling {TEL} or emailing <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<p>To rejoin after opting out, reply <strong>START</strong> or contact us and ask to be added back.</p>

<h2>How to get help</h2>
<p>Reply <strong>HELP</strong> to any message from us for assistance, or contact us directly:</p>
<ul>
<li>Phone or text: <a href="tel:+14142861609">{TEL}</a></li>
<li>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li>Address: {ADDR}, {CITY}, {REGION} {ZIP}</li>
</ul>

<h2>Carrier liability</h2>
<p>Wireless carriers are not liable for delayed or undelivered messages.</p>

<h2>What we store</h2>
<p>We keep your name, mobile number, vehicle details and service history so we can carry out the work and contact you about it. We keep a record of your consent to be texted and of any opt-out request. You can ask us to delete your information at any time using the contact details above, and we will do so unless we are required to keep it for tax or legal reasons.</p>

<h2>Program terms</h2>
<p>The terms of the text messaging programme itself &mdash; message types, frequency, opt-out and carrier liability &mdash; are set out in our <a href="/sms-terms/">SMS Terms &amp; Conditions</a>.</p>

<h2>Changes to this policy</h2>
<p>If we change how we handle text messaging we will update this page and change the date at the top.</p>
</div></div>
{cta_html("Questions About This Policy?", f"Call or text {TEL}, or email {EMAIL} and we will get back to you.")}
'''
    page(p, f"SMS Privacy Policy | {BIZ}",
         "How Sudz Up Detailing LLC handles mobile phone numbers and text messaging, including consent, opt-out and message frequency.",
         graph, body, active=p)
    PAGES.append((p, "0.3", "yearly", ""))


# ────────────────────────────────────────────────────────── crawl-layer files

def build_service_cities():
    """Service x city pages at /services/<service>/<city>/.

    Each entry in SERVICE_CITIES is hand-written for that combination; nothing
    here is generated from a template string. See _build/service_cities.py for
    the rule governing what earns a page.
    """
    smap = {s["slug"]: s for s in SERVICES}
    cmap = {c["slug"]: c for c in CITIES}
    for sc in SERVICE_CITIES:
        s, c = smap[sc["service"]], cmap[sc["city"]]
        if s.get("disabled"): continue
        p = f'/services/{sc["service"]}/{sc["city"]}/'
        url = SITE + p
        t = [("Home", "/"), ("Services", "/services/"),
             (s["name"], f'/services/{sc["service"]}/'), (sc["h1"], p)]
        graph = [org_node(), business_node(), website_node(),
                 {"@type": ["Service", "WebPage"], "@id": f"{url}#webpage", "url": url,
                  "name": sc["title"], "headline": sc["h1"], "description": sc["meta"],
                  "serviceType": s["name"],
                  "provider": {"@id": f"{SITE}/#business"},
                  "areaServed": {"@type": "City", "name": c["name"],
                                 "addressRegion": "WI", "addressCountry": "US"},
                  "isPartOf": {"@id": f"{SITE}/#website"}, "inLanguage": "en-US",
                  "breadcrumb": {"@id": f"{url}#breadcrumb"}},
                 crumb_node(url, t),
                 faq_node(url, sc["faq"])]
        body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">{e(s["name"])} &middot; {e(c["name"])}, WI</p>
  <h1 class="section-title">{e(sc["h1"])}</h1>
  <p class="page-lede">{e(sc["lede"])}</p>
</div>
<div class="prose"><div class="prose-col">
{glance_html(sc["glance"])}
{prose_html(sc["body"])}
</div></div>
{faq_html(sc["faq"])}
{cta_html("Book From " + c["name"], f"Call or text {TEL}. We will tell you honestly whether the drive is worth it for what you need.")}
{related_html("More in " + c["name"], [(f'{smap[x["service"]]["name"]} in {c["name"]}', f'/services/{x["service"]}/{x["city"]}/') for x in SERVICE_CITIES if x["city"] == sc["city"] and x["service"] != sc["service"] and not smap[x["service"]].get("disabled")] + [(f'Auto detailing in {c["name"]}', f'/auto-detailing/{sc["city"]}/')])}
{related_html(s["name"] + " elsewhere", [(f'{cmap[x["city"]]["name"]}, WI', f'/services/{x["service"]}/{x["city"]}/') for x in SERVICE_CITIES if x["service"] == sc["service"] and x["city"] != sc["city"]] + [(f'{s["name"]} overview', f'/services/{sc["service"]}/')])}
'''
        page(p, sc["title"], sc["meta"], graph, body, active="/services/")
        PAGES.append((p, "0.7", "monthly", ""))


def build_commercial():
    """Trade / B2B pages at /commercial/ and /commercial/<slug>/."""
    hub = "/commercial/"
    hub_url = SITE + hub
    trail = [("Home", "/"), ("Commercial", hub)]
    cards = "\n".join(
        f'''  <a href="/commercial/{x["slug"]}/"><span class="card-eyebrow">Commercial</span><h3>{e(x["name"])}</h3><p>{e(x["lede"])}</p></a>'''
        for x in COMMERCIAL if not x.get("disabled"))
    graph = [org_node(), business_node(), website_node(),
             {"@type": "CollectionPage", "@id": f"{hub_url}#webpage", "url": hub_url,
              "name": f"Commercial & Trade Detailing | {BIZ}", "isPartOf": {"@id": f"{SITE}/#website"},
              "inLanguage": "en-US", "breadcrumb": {"@id": f"{hub_url}#breadcrumb"}},
             crumb_node(hub_url, trail)]
    body = f'''{crumbs_html(trail)}
<div class="page-head">
  <p class="section-eyebrow">For Businesses</p>
  <h1 class="section-title">Commercial &amp; Trade<br>Detailing</h1>
  <p class="page-lede">Dealers, fleets and auto businesses that bring units to us in Hartford. Not a lot wash &mdash; the work the lot wash cannot do.</p>
</div>
<div class="cardgrid">
{cards}
</div>
{cta_html("Talk To Us About Trade Work", f"Call or text {TEL}. We will tell you honestly whether we are a fit for the volume and the kind of work you have.")}
'''
    page(hub, f"Commercial & Trade Detailing for Dealers, Fleets & Auto Businesses | {BIZ}",
         "Detailing and reconditioning for car dealers, fleet operators, body shops and auto businesses in Washington County, WI. Overflow, post-repair and protection installs.",
         graph, body, active=hub)
    PAGES.append((hub, "0.7", "monthly", ""))

    for x in COMMERCIAL:
        if x.get("disabled"): continue
        if x.get("disabled"): continue
        p = f'/commercial/{x["slug"]}/'
        url = SITE + p
        t = [("Home", "/"), ("Commercial", hub), (x["name"], p)]
        graph = [org_node(), business_node(), website_node(),
                 {"@type": ["Service", "WebPage"], "@id": f"{url}#webpage", "url": url,
                  "name": x["title"], "headline": x["h1"], "description": x["meta"],
                  "serviceType": x["name"], "audience": {"@type": "BusinessAudience", "name": x["name"]},
                  "provider": {"@id": f"{SITE}/#business"},
                  "isPartOf": {"@id": f"{SITE}/#website"}, "inLanguage": "en-US",
                  "breadcrumb": {"@id": f"{url}#breadcrumb"}},
                 crumb_node(url, t), faq_node(url, x["faq"])]
        body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">Commercial</p>
  <h1 class="section-title">{e(x["h1"])}</h1>
  <p class="page-lede">{e(x["lede"])}</p>
</div>
<div class="prose"><div class="prose-col">
{glance_html(x["glance"])}
{prose_html(x["body"])}
</div></div>
{faq_html(x["faq"])}
{cta_html("Start The Conversation", f"Call or text {TEL}. Tell us what you do and what you get asked for, and we will tell you honestly whether we fit.")}
{related_html("Other commercial services", [(y["name"], f'/commercial/{y["slug"]}/') for y in COMMERCIAL if y["slug"] != x["slug"] and not y.get("disabled")])}
'''
        page(p, x["title"], x["meta"], graph, body, active=hub)
        PAGES.append((p, "0.7", "monthly", ""))


def _build_section(hub, eyebrow, h1_html, lede, items, hub_title, hub_meta, crumb_label, related_label):
    hub_url = SITE + hub
    trail = [("Home", "/"), (crumb_label, hub)]
    cards = "\n".join(
        f'''  <a href="{hub}{x["slug"]}/"><span class="card-eyebrow">{e(eyebrow)}</span><h3>{e(x["name"])}</h3><p>{e(x["lede"])}</p></a>'''
        for x in items)
    graph = [org_node(), business_node(), website_node(),
             {"@type": "CollectionPage", "@id": f"{hub_url}#webpage", "url": hub_url,
              "name": hub_title, "isPartOf": {"@id": f"{SITE}/#website"},
              "inLanguage": "en-US", "breadcrumb": {"@id": f"{hub_url}#breadcrumb"}},
             crumb_node(hub_url, trail)]
    body = f'''{crumbs_html(trail)}
<div class="page-head">
  <p class="section-eyebrow">{e(eyebrow)}</p>
  <h1 class="section-title">{h1_html}</h1>
  <p class="page-lede">{e(lede)}</p>
</div>
<div class="cardgrid">
{cards}
</div>
{cta_html("Not Sure Which Applies?", f"Call or text {TEL}. Tell us the vehicle and the situation and we will tell you what it actually needs.")}
'''
    page(hub, hub_title, hub_meta, graph, body, active=hub)
    PAGES.append((hub, "0.7", "monthly", ""))
    for x in items:
        p = f'{hub}{x["slug"]}/'
        url = SITE + p
        t = [("Home", "/"), (crumb_label, hub), (x["name"], p)]
        graph = [org_node(), business_node(), website_node(),
                 {"@type": ["Service", "WebPage"], "@id": f"{url}#webpage", "url": url,
                  "name": x["title"], "headline": x["h1"], "description": x["meta"],
                  "serviceType": x["name"], "provider": {"@id": f"{SITE}/#business"},
                  "isPartOf": {"@id": f"{SITE}/#website"}, "inLanguage": "en-US",
                  "breadcrumb": {"@id": f"{url}#breadcrumb"}},
                 crumb_node(url, t), faq_node(url, x["faq"])]
        body = f'''{crumbs_html(t)}
<div class="page-head">
  <p class="section-eyebrow">{e(eyebrow)}</p>
  <h1 class="section-title">{e(x["h1"])}</h1>
  <p class="page-lede">{e(x["lede"])}</p>
</div>
<div class="prose"><div class="prose-col">
{glance_html(x["glance"])}
{prose_html(x["body"])}
</div></div>
{faq_html(x["faq"])}
{cta_html("Book It", f"Call or text {TEL} for a straight quote and a realistic turnaround.")}
{related_html(related_label, [(y["name"], f'{hub}{y["slug"]}/') for y in items if y["slug"] != x["slug"]])}
{related_html("Our services", [(sv["name"], f'/services/{sv["slug"]}/') for sv in SERVICES])}
'''
        page(p, x["title"], x["meta"], graph, body, active=hub)
        PAGES.append((p, "0.7", "monthly", ""))


def build_vehicles():
    _build_section("/vehicles/", "By Vehicle", "Detailing By<br>Vehicle Type",
                   "Trucks, SUVs, minivans and luxury interiors each get dirty in their own way and need their own approach.",
                   VEHICLES, f"Detailing by Vehicle Type | {BIZ}",
                   "Truck, SUV, minivan and luxury interior detailing in Hartford, WI. What each vehicle type actually needs.",
                   "Vehicles", "Other vehicle types")
    _build_section("/situations/", "By Situation", "Detailing For<br>The Moment",
                   "Selling, just bought, brand new. Why you are booking changes what the job is.",
                   SITUATIONS, f"Detailing for Selling, Buying and New Cars | {BIZ}",
                   "Detailing before you sell, after buying used, or protecting a new car. Hartford, WI. What each situation actually calls for.",
                   "Situations", "Other situations")
    _build_section("/makes/", "By Make", "Detailing By<br>Make",
                   "Some cars are different enough that the work changes. These are the ones, and what changes.",
                   MAKES, f"Detailing by Make \u2014 Tesla, Porsche, Range Rover, Jeep, F-150, Corvette, Subaru | {BIZ}",
                   "Make-specific detailing in Hartford, WI. Paint hardness, body material, interior materials and design features that change the work, by make.",
                   "Makes", "Other makes")


def build_sitemap():
    urls = []
    for path, prio, freq, extra in PAGES:
        media = ("\n" + extra) if extra else ""
        urls.append(f"""  <url>
    <loc>{SITE}{path}</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>{freq}</changefreq>
    <priority>{prio}</priority>{media}
  </url>""")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"
        xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">
{chr(10).join(urls)}
</urlset>
"""
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(xml)


def build_robots():
    agents = ["*", "Googlebot", "Googlebot-Image", "Googlebot-Video", "Bingbot", "GPTBot",
              "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot",
              "Google-Extended", "Applebot", "Applebot-Extended"]
    blocks = "\n\n".join(f"User-agent: {a}\nAllow: /" for a in agents)
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(
        f"# {BIZ} — https://sudzupdetail.com\n"
        f"# Search and AI crawlers are explicitly welcome.\n\n{blocks}\n\n"
        f"Disallow: /_build/\nDisallow: /_docs/\n\nSitemap: {SITE}/sitemap.xml\n")


def build_llms():
    """llms.txt per the llmstxt.org spec: H1, blockquote summary, optional
    detail paragraphs, then H2 sections that are markdown link lists of the
    form '- [name](url): notes'. An 'Optional' section holds secondary URLs."""
    hours = "; ".join(f"{h[0]} {h[2][:2].lstrip(chr(48))}am-{int(h[3][:2])-12}pm" if h[2] else f"{h[0]} closed" for h in HOURS)
    def L(name, path, note): return f"- [{name}]({SITE}{path}): {note}"
    svc = [L(s["name"], f"/services/{s['slug']}/", f"{s['price']}. {s['card']}") for s in SERVICES if not s.get("hidden")]
    veh = [L(x["name"], f"/vehicles/{x['slug']}/", x["card"] if "card" in x else x["lede"]) for x in VEHICLES]
    sit = [L(x["name"], f"/situations/{x['slug']}/", x["lede"]) for x in SITUATIONS]
    mk  = [L(x["name"], f"/makes/{x['slug']}/", x["lede"]) for x in MAKES]
    com = [L(x["name"], f"/commercial/{x['slug']}/", x["lede"]) for x in COMMERCIAL if not x.get("disabled")]
    cit = [L(f"{c['name']}, WI", f"/auto-detailing/{c['slug']}/", f"{c['drive']} from the shop. {c['lede']}") for c in CITIES]
    gd  = [L(g["h1"], f"/guides/{g['slug']}/", g["card"]) for g in GUIDES]
    cmap = {c["slug"]: c for c in CITIES}; smap = {s["slug"]: s for s in SERVICES}
    combos = [L(f"{smap[x['service']]['name']} in {cmap[x['city']]['name']}, WI", f"/services/{x['service']}/{x['city']}/", x["lede"])
              for x in SERVICE_CITIES if not smap[x["service"]].get("disabled")]
    body = f"""# {BIZ}

> One auto detailing shop at {ADDR}. Customers drive in from across Washington, Waukesha, Ozaukee, Dodge, Fond du Lac and Milwaukee counties. One vehicle at a time; interior, exterior and full details, odor removal, paint correction, ceramic coating, interior protection, engine bays and headlight restoration.

Shop-based, not mobile: every vehicle is brought to the shop in Hartford, Wisconsin. Phone and text {TEL}. Email gio@sudzupdetail.com. Hours: {hours}. Owner: Gio. Pricing is by vehicle size, in three tiers: sedan/coupe, small SUV or mid-size truck, and full-size truck or three-row SUV. Sudz Quick Clean, interior only: $135 / $175 / $225. Sudz Up VIP Clean, full interior plus exterior hand wash, wheels and tires, outside windows and spray sealant: $250 / $285 / $325 (no clay bar or iron removal in the packages). All are starting prices for a vehicle in normal condition. Add-ons \u2014 engine bay $50 add-on; headlight restoration from $135; odor removal, paint correction, ceramic coating and interior protection assessed and quoted per vehicle. Quotes are given before work starts, never at collection.

## Core pages

{L("Home", "/", "What the shop does and why customers drive past closer options.")}
{L("Pricing", "/pricing/", "Every package and add-on with the actual numbers.")}
{L("Reviews", "/reviews/", "Six real Google and Facebook reviews, quoted as written.")}
{L("Contact", "/contact/", "Address, hours, phone, text and email.")}
{L("Book", "/booking/", "Online booking.")}
{L("About", "/about/", "Who runs the shop and how it works.")}

## Services

{chr(10).join(svc)}

## By vehicle, situation and make

{chr(10).join(veh + sit + mk)}

## Commercial and trade

{chr(10).join(com)}

## Guides

{chr(10).join(gd)}

## Where customers drive in from

{chr(10).join(cit)}

## Optional

{chr(10).join(combos)}
{L("Sitemap", "/sitemap.xml", "All URLs.")}
{L("SMS terms", "/sms-terms/", "Text messaging programme terms.")}
{L("SMS privacy", "/sms-privacy-policy/", "Text messaging privacy policy.")}
"""
    open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8").write(body)

def build_js():
    open(os.path.join(ROOT, "assets", "site.js"), "w", encoding="utf-8").write(
        r"""// Sudz Up Detailing - shared behaviour
(function () {
  var MOBILE = '(max-width: 980px)';
  var isMobile = function () { return window.matchMedia(MOBILE).matches; };

  var toggle = document.getElementById('navToggle');
  var links  = document.getElementById('navLinks');
  var menus  = [].slice.call(document.querySelectorAll('.has-menu'));

  function closeMenus(except) {
    menus.forEach(function (li) {
      if (li === except) return;
      li.classList.remove('open');
      var b = li.querySelector('.nav-top');
      if (b) b.setAttribute('aria-expanded', 'false');
    });
  }

  function closeNav() {
    if (!links) return;
    links.classList.remove('open');
    if (toggle) toggle.setAttribute('aria-expanded', 'false');
    closeMenus(null);
  }

  if (toggle && links) {
    toggle.addEventListener('click', function (ev) {
      ev.stopPropagation();
      var open = links.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (!open) closeMenus(null);
    });
  }

  // Open state is JS-driven so Escape can always win. CSS hover-opening made
  // that impossible: the pointer resting on the trigger kept the panel up.
  var hoverEnabled = true;

  function setMenu(li, open) {
    li.classList.toggle('open', open);
    var b = li.querySelector('.nav-top');
    if (b) b.setAttribute('aria-expanded', open ? 'true' : 'false');
  }

  menus.forEach(function (li) {
    var btn = li.querySelector('.nav-top');
    if (!btn) return;

    btn.addEventListener('click', function (ev) {
      ev.stopPropagation();
      closeMenus(li);
      if (isMobile()) {
        // Accordion: tapping the same row again collapses it.
        setMenu(li, !li.classList.contains('open'));
      } else {
        // Desktop: pointerenter has usually opened this already, so a click
        // must not toggle it shut. Clicking only ever opens; the pointer
        // leaving (or Escape) closes.
        setMenu(li, true);
      }
    });

    // Desktop pointer behaviour. Guarded so touch taps do not double-fire.
    li.addEventListener('pointerenter', function (ev) {
      if (ev.pointerType === 'touch' || isMobile() || !hoverEnabled) return;
      closeMenus(li);
      setMenu(li, true);
    });
    li.addEventListener('pointerleave', function (ev) {
      if (ev.pointerType === 'touch' || isMobile()) return;
      setMenu(li, false);
      hoverEnabled = true;   // re-arm once the pointer actually leaves
    });
  });

  // Navigating away via any nav link should collapse the panel first.
  if (links) {
    links.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () { closeNav(); });
    });
  }

  document.addEventListener('click', function (ev) {
    if (links && links.contains(ev.target)) return;
    if (toggle && toggle.contains(ev.target)) return;
    closeMenus(null);
    if (isMobile()) closeNav();
  });

  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    var openLi = document.querySelector('.has-menu.open');
    closeNav();
    // Suppress hover-reopen until the pointer leaves, otherwise a pointer
    // still resting on the trigger would immediately reopen the panel.
    hoverEnabled = false;
    if (openLi) {
      var b = openLi.querySelector('.nav-top');
      if (b) b.focus();
    } else if (toggle && isMobile()) {
      toggle.focus();
    }
  });

  // Crossing the breakpoint must not strand an open mobile panel on desktop.
  var mq = window.matchMedia(MOBILE);
  var onChange = function () { closeNav(); };
  if (mq.addEventListener) mq.addEventListener('change', onChange);
  else if (mq.addListener) mq.addListener(onChange);

  if ('IntersectionObserver' in window) {
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en, i) {
        if (en.isIntersecting) {
          setTimeout(function () { en.target.classList.add('visible'); }, i * 70);
          obs.unobserve(en.target);
        }
      });
    }, { threshold: 0.1 });
    document.querySelectorAll('.fade-up').forEach(function (el) { obs.observe(el); });
  } else {
    document.querySelectorAll('.fade-up').forEach(function (el) { el.classList.add('visible'); });
  }

  document.querySelectorAll('.faq-q').forEach(function (btn, i) {
    if (i === 0) {
      btn.closest('.faq-item').classList.add('open');
      btn.setAttribute('aria-expanded', 'true');
    }
    btn.addEventListener('click', function () {
      var item = btn.closest('.faq-item');
      var open = item.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  });
})();

var lastFocus = null;

// Video controls. State is driven by the media element's own play/pause
// events rather than by the click handler, so the UI cannot drift out of
// sync if playback is stopped by anything other than the button.
(function () {
  document.querySelectorAll('.video-play-hint').forEach(function (btn) {
    var vid = document.getElementById(btn.getAttribute('data-video'));
    if (!vid) return;
    var wrap = vid.closest('.gallery-video');
    var title = btn.getAttribute('data-title') || 'video';
    var bar = wrap ? wrap.querySelector('.video-progress i') : null;

    function paint(playing) {
      if (wrap) wrap.classList.toggle('playing', playing);
      btn.setAttribute('aria-pressed', playing ? 'true' : 'false');
      btn.setAttribute('aria-label', (playing ? 'Pause video: ' : 'Play video: ') + title);
    }

    btn.addEventListener('click', function () {
      if (vid.paused) {
        // Only one clip at a time.
        document.querySelectorAll('.gallery-video video').forEach(function (v) {
          if (v !== vid && !v.paused) v.pause();
        });
        var p = vid.play();
        if (p && p.catch) p.catch(function () { paint(false); });
      } else {
        vid.pause();
      }
    });

    vid.addEventListener('play', function () { paint(true); });
    vid.addEventListener('pause', function () { paint(false); });
    vid.addEventListener('ended', function () { paint(false); });
    vid.addEventListener('timeupdate', function () {
      if (bar && vid.duration) bar.style.width = (vid.currentTime / vid.duration * 100) + '%';
    });
  });

  // Escape stops whatever is playing.
  document.addEventListener('keydown', function (ev) {
    if (ev.key !== 'Escape') return;
    document.querySelectorAll('.gallery-video video').forEach(function (v) {
      if (!v.paused) v.pause();
    });
  });

  // Pause anything scrolled out of view.
  if ('IntersectionObserver' in window) {
    var vo = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting && !en.target.paused) en.target.pause();
      });
    }, { threshold: 0.15 });
    document.querySelectorAll('.gallery-video video').forEach(function (v) { vo.observe(v); });
  }
})();
function openLightbox(src, alt) {
  var lb = document.getElementById('lightbox'), im = document.getElementById('lightboxImg');
  if (!lb || !im) return;
  lastFocus = document.activeElement;
  im.src = src;
  im.alt = alt || 'Auto detailing work by Sudz Up Detailing, Hartford WI';
  lb.classList.add('open');
  document.body.style.overflow = 'hidden';
}
function closeLightbox(ev) {
  var lb = document.getElementById('lightbox');
  if (!lb) return;
  if (!ev || ev.target === lb || (ev.target.classList && ev.target.classList.contains('lightbox-close'))) {
    lb.classList.remove('open');
    document.getElementById('lightboxImg').src = '';
    document.body.style.overflow = '';
    if (lastFocus) { lastFocus.focus(); lastFocus = null; }
  }
}
document.addEventListener('keydown', function (ev) {
  if (ev.key === 'Escape') closeLightbox({ target: document.getElementById('lightbox') });
});

// Booking form: async submit so the customer stays on the page.
(function () {
  var form = document.getElementById('bookingForm');
  if (!form || !form.getAttribute('action')) return;
  var status = document.getElementById('cf-status');
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var name = form.querySelector('#cf-name');
    var phone = form.querySelector('#cf-phone');
    if (!name.value.trim() || !phone.value.trim()) {
      status.textContent = 'Please add your name and mobile number.';
      status.style.color = '#e8a020';
      return;
    }
    var btn = form.querySelector('button[type=submit]');
    btn.disabled = true;
    status.style.color = '';
    status.textContent = 'Sending...';
    fetch(form.getAttribute('action'), {
      method: 'POST',
      body: new FormData(form),
      headers: { Accept: 'application/json' }
    }).then(function (r) {
      if (!r.ok) throw new Error('bad status');
      form.reset();
      status.style.color = '#e8a020';
      status.textContent = 'Thanks, we have your request and will be in touch shortly.';
    }).catch(function () {
      status.style.color = '#e8a020';
      status.textContent = 'Something went wrong. Please call or text 414-286-1609 instead.';
    }).finally(function () { btn.disabled = false; });
  });
})();
""")


def main():
    build_home()
    build_gallery()
    build_testimonials()
    build_services()
    build_service_cities()
    build_commercial()
    build_vehicles()
    build_cities()
    build_guides()
    build_static_pages()
    build_sitemap()
    build_robots()
    build_llms()
    build_js()
    print(f"Built {len(PAGES)} pages")
    for path, prio, _, _ in sorted(PAGES):
        print(f"  {prio}  {path}")


if __name__ == "__main__":
    main()
