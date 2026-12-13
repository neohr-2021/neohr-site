"""Build media-kit.pdf (one US Letter page) from the numbers on partners.html.

Usage (from the repo root):  python3 tools/build-media-kit-pdf.py
Needs Playwright with Chromium. Reads partners.html, so the PDF always
matches the page. Run it after every partners.html numbers refresh and
commit media-kit.pdf together with partners.html.
"""
import base64, html, pathlib, re, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
page = (ROOT / "partners.html").read_text(encoding="utf-8")


def clean(s):
    s = re.sub(r"<wbr>", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).strip()


facts = re.findall(r'<div class="row"><span class="k">(.*?)</span><span class="v num">(.*?)</span></div>', page)
asof = clean(re.search(r'<span class="asof">(.*?)</span>', page).group(1))
tiles_html = re.search(r'<div class="kit-stats">(.*?)</div>\s*</div>\s*<div class="two">', page, re.S)
tiles = re.findall(r'<div><strong[^>]*>(.*?)</strong><span>(.*?)</span>', tiles_html.group(1) if tiles_html else "")
if not facts or not tiles:
    sys.exit("Could not read the numbers from partners.html; layout changed?")

logo = base64.b64encode((ROOT / "email-logo.png").read_bytes()).decode()
F = "/usr/share/fonts/truetype/google-fonts/ofl/dmsans"
font = next(pathlib.Path(F).glob("DMSans*wght*.ttf"), None) if pathlib.Path(F).exists() else None
font_face = f"@font-face{{font-family:Kit;src:url('file://{font}');font-weight:100 900}}" if font else ""

fact_rows = "".join(f"<tr><td>{clean(k)}</td><td class=n>{clean(v)}</td></tr>" for k, v in facts)
tile_cells = "".join(f"<div class=t><b>{clean(a)}</b><span>{clean(b)}</span></div>" for a, b in tiles)

formats = [
    ("Sponsored LinkedIn post", "An original post in Christina's voice showing how your product helps a real job search or hiring task."),
    ("Content series", "Three or four posts over a month on one theme, for repeated, credible exposure."),
    ("Newsletter feature", "A dedicated section in Neo Insights, Christina's LinkedIn newsletter."),
    ("Workshop or webinar", "A co-hosted live session for job seekers or HR teams."),
    ("Paid amplification", "A sponsored post run as a LinkedIn Thought Leader Ad. Quoted separately."),
    ("Expert content", "Recruiter commentary, quotes or articles for your blog, launch or research."),
]
fmt = "".join(f"<div class=f><b>{a}</b><span>{b}</span></div>" for a, b in formats)

doc = f"""<!doctype html><html><head><meta charset=utf-8><style>
{font_face}
@page{{size:Letter;margin:0}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:Kit,'DM Sans',Arial,sans-serif;color:#223249;width:8.5in;height:11in;position:relative}}
.hero{{background:#223249;color:#fff;padding:.35in .55in .28in;display:grid;grid-template-columns:1.15fr 1fr;gap:.35in}}
.logo{{background:#fff;border-radius:8px;padding:6px 10px;display:inline-block;margin-bottom:14px}}
.logo img{{height:34px;display:block}}
.eb{{font-size:8.5pt;letter-spacing:.14em;text-transform:uppercase;color:#F99F30;font-weight:700}}
h1{{font-size:18pt;line-height:1.1;margin:6px 0 10px;font-weight:800}}
.lede{{font-size:9.5pt;line-height:1.45;color:#c9d3df;margin:0}}
table{{width:100%;border-collapse:collapse;background:#fff;color:#223249;border-radius:8px;overflow:hidden;font-size:9pt}}
td{{padding:5px 10px;border-bottom:1px solid #dde3ea}}
td.n{{text-align:right;font-weight:800;font-size:10.5pt}}
.asof{{font-size:7.5pt;color:#c9d3df;margin-top:6px;line-height:1.35}}
.sec{{padding:.16in .55in 0}}
h2{{font-size:12pt;margin:2px 0 6px;font-weight:800}}
.tiles{{display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:#dde3ea;border:1px solid #dde3ea;border-radius:8px;overflow:hidden}}
.t{{background:#fff;padding:7px 12px;display:grid;gap:2px}}
.t b{{font-size:14pt;font-weight:800;line-height:1.05}}
.t span,.f span{{font-size:8pt;color:#56637a;line-height:1.35}}
.fmts{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}}
.f{{border:1px solid #dde3ea;border-radius:8px;padding:6px 10px;display:grid;gap:3px}}
.f b{{font-size:9pt}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:.25in}}
ul{{margin:0;padding-left:15px;font-size:8.3pt;line-height:1.4}}
.book{{margin:.14in .55in 0;border-left:4px solid #F99F30;background:#FFF4E5;border-radius:6px;padding:9px 14px;font-size:8.8pt;line-height:1.4}}
.book b{{color:#223249}}
.foot{{position:absolute;left:0;right:0;bottom:0;background:#007d73;color:#fff;padding:.2in .55in;display:flex;justify-content:space-between;align-items:center;font-size:9pt}}
.foot b{{font-size:11pt}}
.foot a{{color:#fff;font-weight:700;text-decoration:none}}
</style></head><body>
<div class=hero><div>
<div class=logo><img src="data:image/png;base64,{logo}"></div>
<div class=eb>Sponsor media kit</div>
<h1>Reach professionals in life sciences, clinical research and behavioral health</h1>
<p class=lede>Sponsor content from Christina Smith, a recruiter with 20+ years in pharma, biotech and CRO talent acquisition. Her audience is job seekers and hiring professionals who act on practical career advice.</p>
</div><div><table>{fact_rows}</table><div class=asof>{html.escape(asof)}</div></div></div>
<div class=sec><div class=eb style="color:#007d73">Audience</div><h2>Who you'll reach</h2><div class=tiles>{tile_cells}</div></div>
<div class=sec><div class=eb style="color:#007d73">Formats</div><h2>Ways to partner</h2><div class=fmts>{fmt}</div></div>
<div class=book><b>Now booking January 2027.</b> January is the busiest month of the year for job seekers. A limited number of sponsored posts and content series are open. Packages are quoted per campaign.</div>
<div class=sec><div class=two>
<div><h2>Why Christina</h2><ul><li>20+ years in talent acquisition, with recruiting roles at Salix Pharmaceuticals, Bayer, Syneos Health, ABB and Cellectis</li><li>DDI Certified Behavioral-Based Interview Facilitator</li><li>Worldwide Women's Association Professional Excellence honoree, 2026</li></ul></div>
<div><h2>Our standards</h2><ul><li>Clear paid partnership disclosure on every sponsored post</li><li>Written in Christina's own voice, only for products she'd stand behind</li><li>You review drafts before they go live</li><li>Results shared at 7 and 30 days</li></ul></div>
</div></div>
<div class=foot><div><b>Book a Partner Fit Call</b><br><a href="https://calendly.com/christina-smith-neohr/partner-fit-call">calendly.com/christina-smith-neohr/partner-fit-call</a></div>
<div style="text-align:right">info@neohrus.com<br><a href="https://www.neohrus.com/partners.html">neohrus.com/partners.html</a></div></div>
</body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 816, "height": 1056})
    pg.set_content(doc, wait_until="load")
    pg.wait_for_timeout(400)
    # content must end above the footer band
    over = pg.evaluate("(() => { const secs=[...document.querySelectorAll('.sec')]; const last=secs[secs.length-1].getBoundingClientRect().bottom; return last > document.querySelector('.foot').getBoundingClientRect().top - 6; })()")
    pg.pdf(path=str(ROOT / "media-kit.pdf"), format="Letter", print_background=True, margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
    b.close()
print("media-kit.pdf written" + (" (WARNING: content taller than one page)" if over else ""))
