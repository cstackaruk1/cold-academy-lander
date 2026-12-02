"""Build the static site from the Claude canvas source.

Usage:  python3 tools/build.py path/to/CraftShop.dc.html [out_dir]

- Reads the canvas artboard (.dc.html), swaps canvas image ids for files in img/,
  fills in the template values, and writes index.html plus SEO files to out_dir
  (default: the repo root).
- New images added on the canvas must first be saved into img/ and listed in IMG below.
"""
import json, os, re, sys
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1]
OUT = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else REPO
os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)

# canvas image id -> file in img/
IMG = {
    '3eca5c4db15c3261639d1f97f0daba12': 'hero-surfer.jpg',
    'd1ea49600f86786238f79fea311074ba': 'stage-curious.jpg',
    '2eb381f4da367176f50d7a65f7d3c1c4': 'stage-first-dip.jpg',
    'c46b43a77db13a43862d261919b7d267': 'stage-habit.jpg',
    '964161627fbe4513d40071c4c0ee39a2': 'diver.jpg',
    'bf6135a0c77b4013752f0efff8b80895': 'stage-coming-out.jpg',
}
SITE = 'https://coldacademy.com/'
TITLE = 'Cold Academy · Gear for cold-water swimmers, surfers and divers'
DESC = ('Cold Academy makes gear for people who swim, surf and dive in cold water. '
        'Small runs, made in Victoria, BC, where the sea sits at 46 to 53°F all year.')
SOCIAL = 'Gear for people who swim, surf and dive in cold water. Made in Victoria, British Columbia.'
NOINDEX = os.environ.get('NOINDEX') == '1'   # set for staging builds

src = open(SRC, encoding='utf-8').read()
for bid, name in IMG.items():
    if OUT != REPO:
        import shutil; shutil.copy(os.path.join(REPO, 'img', name), os.path.join(OUT, 'img', name))
    src = src.replace('/_blob/' + bid, 'img/' + name)
unknown = re.findall(r'/_blob/[0-9a-f]+', src)
if unknown:
    sys.exit('Unknown canvas images (add them to img/ and IMG): ' + ', '.join(sorted(set(unknown))))

helmet = re.search(r'<helmet>(.*?)</helmet>', src, re.S).group(1)
body = re.search(r'</helmet>(.*?)</x-dc>', src, re.S).group(1)
props = json.loads(re.search(r"data-props='(.*?)'", src, re.S).group(1).replace('&#39;', "'").replace('&amp;', '&'))
accent = props.get('accent', {}).get('default', '#1f3d36')
V = {'accent': accent, 'ground': props.get('ground', {}).get('default', '#e8e1d3')}

temps = [['Jan', 7.9], ['Feb', 7.7], ['Mar', 7.8], ['Apr', 8.6], ['May', 9.7], ['Jun', 10.5],
         ['Jul', 11.5], ['Aug', 11.8], ['Sep', 11.2], ['Oct', 10.3], ['Nov', 9.4], ['Dec', 8.5]]
months = []
for mo, t in temps:
    hi = mo in ('Aug', 'Feb')
    months.append({'mo': mo, 't': f'{t:.1f}', 'f': str(round(t * 9 / 5 + 32)), 'h': f'{t / 14 * 100:.1f}%',
                   'fill': accent if hi else '#8a958c', 'labelColor': accent if hi else '#3e3a33'})
def expand(m):
    return ''.join(re.sub(r'\{\{\s*m\.(\w+)\s*\}\}', lambda x: d[x.group(1)], m.group(1)) for d in months)
body = re.sub(r'<sc-for list="\{\{ months \}\}" as="m"[^>]*>(.*?)</sc-for>', expand, body, flags=re.S)
body = re.sub(r'\{\{\s*(\w+)\s*\}\}', lambda x: V[x.group(1)], body)
if '{{' in body or 'sc-for' in body:
    sys.exit('Unfilled template values left in the page')
body = body.replace('<img src="img/', '<img loading="lazy" src="img/').replace(
    '<img loading="lazy" src="img/hero-surfer.jpg"', '<img fetchpriority="high" src="img/hero-surfer.jpg"')
helmet = helmet.replace('body{margin:0}', 'body{margin:0;background:%s}' % V['ground'])

ld = [{"@context": "https://schema.org", "@type": "Organization", "name": "Cold Academy", "url": SITE,
       "logo": SITE + "icon-512.png", "email": "hello@coldacademy.com", "description": DESC,
       "address": {"@type": "PostalAddress", "addressLocality": "Victoria", "addressRegion": "BC", "addressCountry": "CA"}},
      {"@context": "https://schema.org", "@type": "WebSite", "name": "Cold Academy", "url": SITE}]
robots = 'noindex, nofollow' if NOINDEX else 'index, follow'
html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{SITE}">
<meta name="theme-color" content="{accent}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Cold Academy">
<meta property="og:locale" content="en_CA">
<meta property="og:url" content="{SITE}">
<meta property="og:title" content="Cold Academy · Get in more often. Stay in longer.">
<meta property="og:description" content="{SOCIAL}">
<meta property="og:image" content="{SITE}img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Cold Academy · Get in more often. Stay in longer.">
<meta name="twitter:description" content="{SOCIAL}">
<meta name="twitter:image" content="{SITE}img/og.jpg">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{helmet.strip()}
</head>
<body>
{body.strip()}
</body>
</html>
'''
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)

# supporting files (regenerated so the accent color stays in sync)
open(os.path.join(OUT, 'favicon.svg'), 'w').write(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="{accent}"/>'
    '<text x="32" y="43" text-anchor="middle" font-family="Georgia, serif" font-style="italic" font-size="30" fill="#e8e1d3">ca</text></svg>\n')
def icon(size, path):
    im = Image.new('RGB', (size, size), accent); d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype('DejaVuSerif-Italic.ttf', int(size * 0.46))
    except Exception: f = ImageFont.load_default()
    d.text((size / 2, size * 0.52), 'ca', font=f, fill='#e8e1d3', anchor='mm'); im.save(path)
icon(180, os.path.join(OUT, 'apple-touch-icon.png')); icon(512, os.path.join(OUT, 'icon-512.png'))
if OUT != REPO:
    import shutil; shutil.copy(os.path.join(REPO, 'img', 'og.jpg'), os.path.join(OUT, 'img', 'og.jpg'))
open(os.path.join(OUT, 'robots.txt'), 'w').write(
    'User-agent: *\nDisallow: /\n' if NOINDEX else 'User-agent: *\nAllow: /\n\nSitemap: https://coldacademy.com/sitemap.xml\n')
open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    '  <url><loc>https://coldacademy.com/</loc></url>\n</urlset>\n')
print('Built', os.path.join(OUT, 'index.html'), '(staging, noindex)' if NOINDEX else '(production)')
