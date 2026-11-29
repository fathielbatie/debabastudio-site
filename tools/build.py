"""Builds the Debaba Studio Productions static site. Run from the repo root: python -I tools/build.py
Writes index.html, story.html, terms.html, 404.html, games/*.html, sitemap.xml, robots.txt, llms.txt.
Never touches app-ads.txt, privacy.html or CNAME. Game facts live in tools/games.py."""
import json, html, pathlib, sys, datetime
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from games import GAMES, TAGLINES, MOSAIC, SIZE

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://debabastudio.com"
NAME = "Debaba Studio Productions"
EMAIL = "debabastudio@gmail.com"
TODAY = "2026-11-28"
BY = {g["slug"]: g for g in GAMES}
e = html.escape
assert set(MOSAIC) == set(BY) and set(TAGLINES) == set(BY), "every game needs a tile and a tagline"

def ld(obj):
  return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "</script>"

ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": NAME, "legalName": NAME, "alternateName": ["Debaba", "Debaba Studios"],
  "url": SITE + "/", "logo": SITE + "/assets/brand/debaba-badge-512.png", "email": EMAIL,
  "foundingLocation": {"@type": "Place", "name": "Doha, Qatar"}, "address": {"@type": "PostalAddress", "addressLocality": "Doha", "addressCountry": "QA"},
  "founder": [{"@type": "Person", "name": "Fathi", "jobTitle": "Producer"}, {"@type": "Person", "name": "Firas", "jobTitle": "Co-creator"}],
  "description": "Debaba Studio Productions is a game studio in Doha, Qatar, run by two brothers, Fathi and Firas."}

ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true" shape-rendering="crispEdges"><path fill="currentColor" d="M2 7h8V4h2v2h2v4h-2v2h-2V9H2z"/></svg>'
PLAY = '<svg viewBox="0 0 16 16" aria-hidden="true" shape-rendering="crispEdges"><path fill="currentColor" d="M4 2h2v1h2v1h2v1h2v1h2v4h-2v1h-2v1H8v1H6v1H4z"/></svg>'

# Pause muted loops for visitors who ask for less motion.
CALM_JS = """<script>
let saved = null; try { saved = localStorage.getItem('debaba.calm'); } catch (e) {}
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches || saved === '1';
if (calm) document.documentElement.classList.add('calm');
document.querySelectorAll('.motion-toggle').forEach(b => {
  const sync = () => { const on = document.documentElement.classList.contains('calm'); b.setAttribute('aria-pressed', on); b.textContent = on ? 'Play motion' : 'Pause motion'; };
  sync();
  b.addEventListener('click', () => {
    const on = document.documentElement.classList.toggle('calm');
    try { localStorage.setItem('debaba.calm', on ? '1' : '0'); } catch (e) {}
    document.querySelectorAll('video[autoplay]').forEach(v => on ? v.pause() : (v.classList.contains('hoverplay') && matchMedia('(hover: hover)').matches) || v.play().catch(() => {}));
    sync();
  });
});
if (calm) document.querySelectorAll('video[autoplay]').forEach(v => { v.removeAttribute('autoplay'); v.pause(); });
// With a mouse, tile videos wait for the pointer.
if (!calm && matchMedia('(hover: hover)').matches) document.querySelectorAll('video.hoverplay').forEach(v => {
  v.removeAttribute('autoplay'); v.pause();
  const a = v.closest('a'), on = () => v.play().catch(() => {}), off = () => v.pause();
  a.addEventListener('mouseenter', on); a.addEventListener('focus', on); a.addEventListener('mouseleave', off); a.addEventListener('blur', off);
});
</script>"""

def page(path, title, desc, body, *, depth=0, current="", schema=None, image="/assets/brand/og-debaba.png"):
  up = "../" * depth
  url = SITE + "/" + ("" if path == "index.html" else path)
  graph = [ORG, {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": NAME, "publisher": {"@id": SITE + "/#org"}, "inLanguage": "en"}] + (schema or [])
  nav = "".join(f'<a href="{up}{href}"{" aria-current=\"page\"" if current == key else ""}>{label}</a>' for key, href, label in
    [("games", "index.html#games", "Games"), ("story", "story.html", "Our story"), ("contact", "index.html#contact", "Contact")])
  game_links = "".join(f'<li><a href="{up}games/{g["slug"]}.html">{e(g["name"])}</a></li>' for g in GAMES)
  out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0F2A52">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}favicon.png" type="image/png">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<link rel="preload" href="{up}assets/fonts/Righteous.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{up}assets/fonts/vt323.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/site.css?v=20261129b">
{ld({"@context": "https://schema.org", "@graph": graph})}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head"><div class="wrap">
  <a class="brand" href="{up}index.html" aria-label="{NAME}, home"><img src="{up}assets/brand/debaba-badge.webp" alt="" width="44" height="44"><span><strong>DEBABA</strong><small>STUDIO PRODUCTIONS</small></span></a>
  <nav class="nav" aria-label="Main">{nav}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="site-foot"><div class="wrap">
  <div><h2>{NAME}</h2><p>Fathi and Firas, making games in Doha, Qatar.</p><p><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
  <div><h2>Games</h2><ul>{game_links}</ul></div>
  <div><h2>Studio</h2><ul><li><a href="{up}story.html">Our story</a></li><li><a href="{up}privacy.html">Privacy policy</a></li><li><a href="{up}terms.html">Terms of use</a></li></ul></div>
  <p class="small">&copy; 2026 {NAME}. All games and art are original. Screens marked "work in progress" may change.</p>
</div></footer>
{CALM_JS}
</body>
</html>
"""
  dest = ROOT / path
  dest.parent.mkdir(parents=True, exist_ok=True)
  dest.write_text(out, encoding="utf-8")
  return url

def dims(name):
  w, h = Image.open(ROOT / "assets/games" / f"{name}.webp").size
  return f'width="{w}" height="{h}"'

def title_html(g):
  return e(g["name"]) + (f' <span lang="ar" dir="rtl">{g["ar"]}</span>' if g.get("ar") else "")

def tile_media(g, up=""):
  s = g["slug"]
  if s == "glowbind":
    return (f'<img class="logo pixel" src="{up}assets/games/glowbind-logo.png" alt="" width="232" height="36">'
            f'<video class="pixel hoverplay" autoplay muted loop playsinline preload="none" poster="{up}assets/video/glowbind-loop-poster.webp" aria-hidden="true">'
            f'<source src="{up}assets/video/glowbind-loop.mp4" type="video/mp4"></video>')
  if s == "ribbit-trap":
    return (parallax(up) + clip(up, "ribbit-clips", pixel=True)
            + f'<img class="logo pixel" src="{up}assets/games/ribbit-logo.png" alt="" width="234" height="126">')
  if s == "rise-and-shine":
    return (clip(up, "riseandshine-clips") +
            f'<img class="logo" src="{up}assets/games/riseandshine-logo.webp" alt="" width="1200" height="574" loading="lazy">')
  if s == "glowgrid":
    return (f'<img src="{up}assets/games/glowgrid-bg.webp" alt="" loading="lazy" decoding="async">'
            f'<img class="logo" src="{up}assets/games/glowgrid-logo.webp" alt="" width="800" height="440" loading="lazy">'
            f'<div class="gg" aria-hidden="true">'
            f'<img class="ph p1" src="{up}assets/games/glowgrid-shot-1.webp" alt="" loading="lazy"><img class="ph p2" src="{up}assets/games/glowgrid-shot-2.webp" alt="" loading="lazy"></div>')
  img = f'<img{" class=\"pixel\"" if g["pixel"] else ""} src="{up}assets/games/{g["cover"]}.webp" alt="" loading="lazy" decoding="async">'
  if s == "counterbound":
    heroes = "".join(f'<img src="{up}assets/sprites/cb-{n}.png" alt="" loading="lazy">' for n in ["hanabi", "ryujin", "arakawa", "soruto"])
    return (img + f'<div class="lineup" aria-hidden="true">{heroes}</div>'
            f'<img class="logo pixel" src="{up}assets/games/counterbound-logo.png" alt="" width="122" height="64" loading="lazy">')
  if s == "al-qadeh":
    return f'<img class="pixel" src="{up}assets/games/alqadeh-title.webp" alt="" loading="lazy" decoding="async"><i class="crt" aria-hidden="true"></i>'
  if s == "counterbound-past-beyond":
    return (img + f'<img class="alt" src="{up}assets/games/pastbeyond-shot-1.webp" alt="" loading="lazy" decoding="async">'
            f'<img class="logo pixel" src="{up}assets/games/pastbeyond-logo.png" alt="" width="222" height="108" loading="lazy">')
  alt = {"rise-and-shine": "riseandshine-shot-1", "counterbound-past-beyond": "pastbeyond-shot-1"}.get(s)
  return img + (f'<img class="alt" src="{up}assets/games/{alt}.webp" alt="" loading="lazy" decoding="async">' if alt else "")

def clip(up, name, pixel=False):
  """A short gameplay loop that fades in behind the logo while the pointer is on the tile (no autoplay, so phones never download it)."""
  return (f'<video class="alt hoverplay{" pixel" if pixel else ""}" muted loop playsinline preload="none" poster="{up}assets/video/{name}-poster.webp" aria-hidden="true">'
          f'<source src="{up}assets/video/{name}.mp4" type="video/mp4"></video>')

def parallax(up=""):
  layers = "".join(f'<i class="l{i}" style="background-image:url({up}assets/sprites/ribbit-{n}.png)"></i>' for i, n in enumerate(["far", "mid", "near"], 1))
  return f'<div class="parallax" aria-hidden="true">{layers}<span class="pip sprite" style="background-image:url({up}assets/sprites/pip-idle.png)"></span></div>'

# ---------- home ----------
LOGO_TILES = {"ribbit-trap", "rise-and-shine", "glowbind", "glowgrid", "al-qadeh", "counterbound-past-beyond", "counterbound"}  # tiles whose art carries the game's own logo
tiles = "".join(
  f'<li class="{SIZE.get(s, "")}"><a class="tile t-{s}{" has-logo" if s in LOGO_TILES else ""}" href="games/{s}.html">{tile_media(BY[s])}'
  f'<span class="plate"><b>{e(BY[s]["name"])}</b><span class="chip status">{e(BY[s]["status"])}</span>'
  f'<span class="hook"><span class="sr">: </span>{e(TAGLINES[s])}</span></span></a></li>' for s in MOSAIC)

WALKERS = [("brindle", 34, 0), ("colter", 30, -4), ("crumb", 28, -9), ("ripper", 32, -14), ("mister-tidy", 36, -19), ("old-stump", 40, -25), ("thirteen", 29, -21), ("viper", 31, -2), ("hollis", 33, -30)]
parade = "".join(f'<span class="walker sprite" style="background-image:url(assets/sprites/gb-{n}.png);--dur:{d}s;--delay:{dl}s;--rest:{8 + i * 10}%"></span>'
  for i, (n, d, dl) in enumerate(WALKERS))

FAQ = [
  ("Who makes Debaba games?", "Debaba Studio Productions is two brothers from Doha, Qatar: Fathi, the producer, and Firas, the co-creator. Fathi's son is creative director on Rise and Shine."),
  ("Where does the name Debaba come from?", "Debaba was a childhood nickname between the two brothers. The big friendly guy on the studio badge is Debaba."),
  ("Which games is Debaba making?", "Glowgrid, Glowbind, Ribbit Trap, Al-Qa'deh, Counterbound, Rise and Shine and Counterbound: Past Beyond, with more ideas on the way."),
  ("Can I play a Debaba game now?", "Not yet. Every Debaba game is still in development, and no release dates are announced."),
  ("When is Glowbind coming to Steam?", "Glowbind is in development for PC on Steam, then Android and iOS. Its Steam page is coming soon; no release date is announced yet."),
  ("How do I contact the studio?", f"Email {EMAIL}. Press, streamers and players are all welcome."),
]
faq_html = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)
faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
itemlist = {"@type": "ItemList", "name": "Games by Debaba Studio Productions", "itemListElement": [
  {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/games/{g['slug']}.html", "name": g["name"]} for i, g in enumerate(GAMES)]}

# Cameos on the parade ground, each a real sprite from its own game: Glowgrid blocks clear a line, Hanabi (Counterbound)
# stands guard, an Al-Qa'deh card flips, and Pip (Ribbit Trap) licks a fly out of the air. The script below runs Pip.
PLAYGROUND = (
  '<span class="cameo gg-blocks"><i class="b1"></i><i class="b2"></i><i class="b3"></i><i class="b4"></i><i class="drop"></i></span>'
  '<img class="cameo hanabi sprite" src="assets/sprites/cb-hanabi.png" alt="" width="72" height="96">'
  '<span class="cameo card3d"><img class="face" src="assets/sprites/card-as.png" alt="" width="60" height="84"><img class="back" src="assets/sprites/card-back.png" alt="" width="60" height="84"></span>'
  '<span class="cameo fly sprite" style="background-image:url(assets/sprites/fly.png)"></span>'
  '<span class="cameo pipbox"><span class="pip2 sprite" style="background-image:url(assets/sprites/pip-idle.png)"></span></span>')
PIP_JS = """<script>
(() => {
  const box = document.querySelector('.pipbox'), pip = box && box.firstElementChild, fly = document.querySelector('.cameo.fly');
  if (!pip) return;
  const calm = () => document.documentElement.classList.contains('calm');
  const A = { idle: 8, tongue: 8, proud: 8, jump: 6, land: 6, croak: 8, smug: 8 };
  let anim = 'idle', f = 0, queue = [], wait = 0;
  const set = (a) => { anim = a; f = 0; pip.style.backgroundImage = 'url(assets/sprites/pip-' + a + '.png)'; };
  const plan = () => ['flyin', 'tongue', 'proud', 'idle', 'jump', 'land', 'idle', 'smug', 'idle'];
  queue = plan();
  setInterval(() => {
    if (calm()) return;
    if (wait > 0) { wait--; f = (f + 1) % A[anim]; pip.style.backgroundPositionX = (-f * pip.offsetWidth) + 'px'; return; }
    f++;
    if (anim === 'tongue' && f === 3) fly.classList.remove('in');          // caught
    if (anim === 'jump' && f === 1) box.classList.add('air');
    if (anim === 'land' && f === 1) box.classList.remove('air');
    if (f >= A[anim]) {
      const next = queue.shift() || (queue = plan(), queue.shift());
      if (next === 'flyin') { fly.classList.add('in'); set('idle'); wait = 18; }
      else if (next === 'idle') { set('idle'); wait = 16; }
      else set(next);
      f = 0;
    }
    pip.style.backgroundPositionX = (-f * pip.offsetWidth) + 'px';
  }, 90);
  box.addEventListener('click', () => { if (!calm()) { queue.unshift('idle'); set('croak'); } });
})();
</script>"""

home = f"""
<section class="hero" aria-labelledby="hero-title">
  <div class="wrap">
    <div>
      <h1 id="hero-title">We make<br>the games<br><em>we wanted<br>as kids.</em></h1>
      <p class="lede">We're Fathi and Firas, two brothers from Doha, Qatar. We've loved games since we were kids, and now we're trying to make it as an indie studio.</p>
      <div class="hero-actions"><a class="btn" href="#games">See the games {ARROW}</a><a class="btn ghost" href="#trailer">{PLAY} Watch</a></div>
    </div>
    <div class="mascot">
      <img src="assets/brand/debaba-badge.webp" alt="The Debaba badge: a big, friendly guy in a red shirt, flexing" width="640" height="640" fetchpriority="high">
      <p class="p-tags" aria-label="Player one: Firas. Player two: Fathi."><span><i></i>P1 FIRAS</span><span><i></i>P2 FATHI</span></p>
    </div>
  </div>
  <div class="parade"><div aria-hidden="true">{parade}{PLAYGROUND}</div><button class="motion-toggle" type="button" aria-pressed="false">Pause motion</button></div>
</section>

{PIP_JS}
<section class="games" id="games" aria-labelledby="games-title"><div class="wrap">
  <div class="head-row"><h2 id="games-title">The lineup</h2><p>All in development · real screens from our builds</p></div>
  <ul class="mosaic">{tiles}</ul>
</div></section>

<section class="feature" id="trailer" aria-labelledby="trailer-title"><div class="wrap">
  <div>
    <h2 id="trailer-title">Glowbind</h2>
    <p class="lede">Outlive the night in the Glowfield. Coming to Steam.</p>
    <p><a class="btn" href="games/glowbind.html">See Glowbind {ARROW}</a></p>
  </div>
  <div class="screen pixel"><video controls preload="none" playsinline poster="assets/video/glowbind-loop-poster.webp" aria-label="Glowbind trailer, 31 seconds"><source src="assets/video/glowbind-trailer.mp4" type="video/mp4"></video></div>
</div></section>

<section class="brothers" aria-labelledby="bro-title"><div class="wrap">
  <h2 id="bro-title">Meet the brothers</h2>
  <div class="grid">
    <div class="pcard"><img class="portrait" src="assets/brand/firas-pixel.png" alt="Pixel-art portrait of Firas: glasses, moustache, red plaid shirt over a grey hoodie" width="89" height="80" loading="lazy"><p class="tag">P1</p><h3>Firas</h3><p>Co-creator. Writes the worlds and characters, and playtests every build.</p></div>
    <div class="center">
      <img src="assets/brand/debaba-badge.webp" alt="" width="210" height="210" loading="lazy">
      <p class="nickname latin">DEBABA</p>
      <p class="gloss">Our childhood nickname.<br>He's the big guy on the badge.</p>
    </div>
    <div class="pcard"><img class="portrait" src="assets/brand/fathi-pixel.png?v=2" alt="Pixel-art portrait of Fathi: short dark hair, full beard, black polo shirt" width="137" height="135" loading="lazy"><p class="tag">P2</p><h3>Fathi</h3><p>Producer. Turns ideas into builds and ships them.</p></div>
  </div>
  <p class="center-link"><a class="btn ghost" href="story.html">Our story {ARROW}</a></p>
</div></section>

<section class="faq" aria-labelledby="faq-title"><div class="wrap">
  <h2 id="faq-title">Quick answers</h2>
  {faq_html}
</div></section>

<section class="contact" id="contact" aria-labelledby="contact-title"><div class="wrap">
  <h2 id="contact-title">Say hello</h2>
  <p class="lede">Players, press, streamers and partners.</p>
  <a class="btn" href="mailto:{EMAIL}">{EMAIL}</a>
</div></section>
"""
urls = [page("index.html", f"{NAME}: two brothers making games in Doha, Qatar",
  "Debaba Studio Productions is an indie game studio in Doha, Qatar, run by brothers Fathi and Firas, who have loved games since they were kids.",
  home, schema=[faq_ld, itemlist])]

# ---------- story ----------
story = f"""
<div class="wrap doc">
  <p class="crumbs"><a href="index.html">Home</a> / Our story</p>
  <h1>Our story</h1>
  <div class="story-head"><img src="assets/brand/debaba-badge.webp" alt="The Debaba badge: a big, friendly guy in a red shirt, flexing" width="160" height="160"><div>
  <p class="nickname latin">DEBABA</p>
  <p class="lede">Debaba was our nickname when we were kids. The big guy flexing on our badge is him.</p></div></div>
  <h2>Where it started</h2>
  <p>Some brothers share a room. Firas and I shared games. They were the thing we loved most, and we loved them together: playing them, arguing about them, and drawing the worlds we wished someone would make.</p>
  <p>Nobody made them. So now we do.</p>
  <h2>Firas</h2>
  <p>Firas has always had the ideas. He writes the worlds and the characters, and he plays every build we make. When something isn't fun yet, he tells me, and he's usually right. Counterbound began as worlds the two of us wrote together, and it is still his more than mine.</p>
  <p>My job is to help him get those ideas out of our heads and into something you can actually play. Of everything I work on, this is the work I care about most.</p>
  <h2>Me</h2>
  <p>I'm Fathi. I produce: I plan the builds, fix what breaks and ship. Every promise on this site is one I'm responsible for keeping.</p>
  <h2>It runs in the family</h2>
  <p>My son is creative director on <a href="games/rise-and-shine.html">Rise and Shine</a>. On that game, his word on story, characters and tone is final.</p>
  <h2>What we promise</h2>
  <ul>
    <li>Our own worlds, characters, art and music.</li>
    <li>In Glowgrid, money never buys score.</li>
    <li>No accounts needed, and your progress stays on your device wherever we can manage it.</li>
    <li>Arabic and English, and games from home like <a href="games/al-qadeh.html">Al-Qa'deh</a>, built on Levantine card games.</li>
  </ul>
  <p>Thank you for being here this early. It means more to us than you'd think.</p>
  <p class="sign">Fathi, for Firas and me</p>
  <p style="margin-top:32px"><a class="btn" href="index.html#games">See the games {ARROW}</a></p>
</div>
"""
urls.append(page("story.html", f"Our story | {NAME}",
  "Fathi and Firas, brothers from Doha, on how a childhood nickname and a shared love of games became Debaba Studio Productions.",
  story, current="story", schema=[{"@type": "AboutPage", "url": SITE + "/story.html", "about": {"@id": SITE + "/#org"}}]))

# ---------- game pages ----------
for i, g in enumerate(GAMES):
  up, s = "../", g["slug"]
  nxt = GAMES[(i + 1) % len(GAMES)]
  if s == "glowbind":
    hero = f'<img class="logo pixel" src="{up}assets/games/glowbind-logo.png" alt="Glowbind logo" width="232" height="36"><video class="pixel" autoplay muted loop playsinline poster="{up}assets/video/glowbind-loop-poster.webp" aria-hidden="true"><source src="{up}assets/video/glowbind-loop.mp4" type="video/mp4"></video>'
  elif s == "ribbit-trap":
    hero = parallax(up) + f'<img class="logo pixel" src="{up}assets/games/ribbit-logo.png" alt="Ribbit Trap logo" width="234" height="126">'
  elif s == "glowgrid":
    hero = f'<img src="{up}assets/games/glowgrid-bg.webp" alt=""><img class="logo" src="{up}assets/games/glowgrid-logo.webp" alt="Glowgrid logo" width="800" height="440">'
  elif s == "al-qadeh":
    hero = f'<img class="pixel" src="{up}assets/games/alqadeh-title.webp" alt="Al-Qa&#39;deh title screen">'
  elif s == "counterbound":
    hero = f'<img src="{up}assets/games/{g["cover"]}.webp" alt="Counterbound key art"><img class="logo pixel" src="{up}assets/games/counterbound-logo.png" alt="Counterbound logo" width="122" height="64">'
  elif s == "counterbound-past-beyond":
    hero = f'<img src="{up}assets/games/{g["cover"]}.webp" alt="Counterbound: Past Beyond key art"><img class="logo pixel" src="{up}assets/games/pastbeyond-logo.png" alt="Past Beyond logo" width="222" height="108">'
  elif s == "rise-and-shine":
    hero = f'<div class="logo-stage"><img class="logo" src="{up}assets/games/riseandshine-logo.webp" alt="Rise and Shine logo" width="1200" height="574"></div>'
  else:
    hero = f'<img{" class=\"pixel\"" if g["pixel"] else ""} src="{up}assets/games/{g.get("hero", g["cover"])}.webp" alt="{e(g["name"])} key art" {dims(g.get("hero", g["cover"]))}>'
  shots = "".join(f'<figure{" class=\"pixel\"" if g["pixel"] else ""}><img src="{up}assets/games/{n}.webp" alt="{e(alt)}" {dims(n)} loading="lazy" decoding="async"><figcaption>Work in progress</figcaption></figure>' for n, alt in g["shots"])
  if s == "glowbind":
    shots = f'<figure class="pixel"><video controls preload="none" playsinline poster="{up}assets/video/glowbind-loop-poster.webp" aria-label="Glowbind trailer"><source src="{up}assets/video/glowbind-trailer.mp4" type="video/mp4"></video><figcaption>Trailer · work in progress</figcaption></figure>' + shots
  if s in ("ribbit-trap", "rise-and-shine"):
    clipname = {"ribbit-trap": "ribbit-clips", "rise-and-shine": "riseandshine-clips"}[s]
    shots = (f'<figure{" class=\"pixel\"" if g["pixel"] else ""}><video controls muted loop playsinline preload="none" poster="{up}assets/video/{clipname}-poster.webp" aria-label="{e(g["name"])} gameplay clip">'
             f'<source src="{up}assets/video/{clipname}.mp4" type="video/mp4"></video><figcaption>Gameplay · work in progress</figcaption></figure>') + shots
  if s == "glowgrid":
    shots = shots.replace("<figure>", '<figure style="max-width:420px">')
  facts = "".join(f"<dt>{k}</dt><dd>{v}</dd>" for k, v in [
    ("Status", e(g["status"])), ("Platforms", e(", ".join(g["platforms"]))), ("Genre", e(", ".join(g["genre"]))),
    ("Engine", e(g["engine"])), ("Studio", f'<a href="../story.html">Debaba</a>'), ("Release", "Not announced")])
  body = f"""
<section class="g-hero{" pixel" if g["pixel"] else ""}">{hero}
  <div class="wrap"><div class="g-title">
    <p class="crumbs"><a href="../index.html">Home</a> / <a href="../index.html#games">Games</a> / {e(g["name"])}</p>
    <h1>{title_html(g)}</h1>
    <p>{e(g["line"])}</p>
    <ul class="chips"><li class="chip status">{e(g["status"])}</li>{"".join(f'<li class="chip">{e(p)}</li>' for p in g["platforms"])}</ul>
  </div></div>
</section>
<section class="g-body"><div class="wrap">
  <div class="cols">
    <div>
      <h2>The game</h2>
      <p class="lede">{e(g["summary"])}</p>
      <ul class="points">{"".join(f"<li>{e(p)}</li>" for p in g["points"])}</ul>
    </div>
    <aside><dl class="facts">{facts}</dl>
      <p style="margin-top:20px"><a class="btn" href="mailto:{EMAIL}?subject={e(g["name"])}">Get updates</a></p></aside>
  </div>
  {f'<div class="shots">{shots}</div>' if shots else ""}
  <div class="next-game"><a class="btn ghost" href="../index.html#games">All games</a><a class="btn" href="{nxt["slug"]}.html">Next: {e(nxt["name"])} {ARROW}</a></div>
</div></section>
"""
  game_ld = {"@type": "VideoGame", "@id": f"{SITE}/games/{s}.html#game", "name": g["name"], "url": f"{SITE}/games/{s}.html",
    "description": g["summary"], "genre": g["genre"], "gamePlatform": g["platforms"], "image": f"{SITE}/assets/games/{g['cover']}.webp",
    "author": {"@id": SITE + "/#org"}, "publisher": {"@id": SITE + "/#org"}, "creativeWorkStatus": g["status"],
    "inLanguage": ["en", "ar"] if g.get("ar") or s == "ribbit-trap" else ["en"]}
  if g.get("ar"): game_ld["alternateName"] = g["ar"]
  if s == "glowbind":
    game_ld["trailer"] = {"@type": "VideoObject", "name": "Glowbind trailer", "description": "Gameplay trailer for Glowbind.", "contentUrl": SITE + "/assets/video/glowbind-trailer.mp4",
      "thumbnailUrl": SITE + "/assets/video/glowbind-loop-poster.webp", "uploadDate": TODAY, "duration": "PT31S"}
  crumbs = {"@type": "BreadcrumbList", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
    {"@type": "ListItem", "position": 2, "name": "Games", "item": SITE + "/#games"},
    {"@type": "ListItem", "position": 3, "name": g["name"], "item": f"{SITE}/games/{s}.html"}]}
  urls.append(page(f"games/{s}.html", f"{g['name']}: {g['line'].rstrip('.')} | Debaba", g["summary"][:300], body,
    depth=1, current="games", schema=[game_ld, crumbs], image=f"/assets/games/{g['cover']}.webp"))

# ---------- terms ----------
terms = f"""
<div class="wrap doc">
  <p class="crumbs"><a href="index.html">Home</a> / Terms of use</p>
  <h1>Terms of use</h1>
  <p class="updated">Last updated {datetime.date.fromisoformat(TODAY).strftime('%d %B %Y').lstrip('0')}</p>
  <p>These terms apply to this website and to every game published by {NAME} ("Debaba", "we", "us"): Glowgrid, Glowbind, Al-Qa'deh, Ribbit Trap, Counterbound, Counterbound: Past Beyond, Rise and Shine, and any later game that links here. By playing one of our games or using this site, you agree to these terms. If you don't agree, please don't use them.</p>
  <h2>1. Who we are</h2>
  <p>{NAME} is an independent game studio in Doha, Qatar, run by two brothers. Contact: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  <h2>2. Store terms come first</h2>
  <p>If you get a game from Google Play, the Apple App Store, Steam, a web portal or another store, that store's terms also apply. Where a store's terms give you more rights than these terms, the store's terms win. Apple is not responsible for our games or for support; we are.</p>
  <h2>3. Your licence to play</h2>
  <p>We give you a personal, non-exclusive, non-transferable, revocable licence to download and play our games for your own non-commercial use, on devices you own or control. You may not copy, sell, rent, reverse-engineer, decompile or modify our games, except where the law allows it.</p>
  <h2>4. Age</h2>
  <p>Each game carries the age rating shown on its store page. If you are under the age of digital consent where you live (13 in many countries), a parent or guardian must agree to these terms for you and should manage any purchases.</p>
  <h2>5. Purchases, subscriptions and virtual items</h2>
  <ul>
    <li>Payments are handled by the store you buy from. We never see your card details.</li>
    <li>Subscriptions (for example Glowgrid's ad-free subscription) renew automatically until you cancel them in your store account. Cancelling stops the next renewal.</li>
    <li>Coins, gems, skins and other virtual items are a licence to use content inside the game. They have no real-world value, cannot be cashed out and cannot be transferred, except where a store or the law says otherwise.</li>
    <li>Refunds follow the policy of the store you bought from.</li>
    <li>If a game ever offers items with random outcomes, it will show the odds before you buy.</li>
    <li>A season pass (such as Glowgrid's) unlocks that season's premium reward track. It gives cosmetic rewards, never coins or score.</li>
    <li>Gift codes and event rewards are free. Each can be redeemed once per player, may be limited to certain players, and may expire.</li>
    <li>Fair play: in Glowgrid, paid items never buy score.</li>
  </ul>
  <h2>6. Ads</h2>
  <p>Some free games show ads from partner networks. How ads use data is explained in our <a href="privacy.html">privacy policy</a>. If a game offers an optional rewarded ad, you get the reward shown before you watch. If the ad fails to load, the reward may not be given.</p>
  <h2>6a. Google Play Games and cloud saves</h2>
  <p>If you sign in with Google Play Games, your achievements, leaderboards and cloud saves are handled by Google under Google's own terms. Saves and save codes are a convenience: keep your device backed up, because we can't always restore lost progress.</p>
  <h2>7. Fair play</h2>
  <p>Don't cheat, exploit bugs on purpose, use bots or modified clients, or disrupt other players. We may reset progress or remove access that was gained this way.</p>
  <h2>8. Test builds</h2>
  <p>Closed tests, prototypes and early builds are unfinished. They may have bugs, change or lose progress, and may end at any time. Please don't share test builds or their content unless we say you can. If you send us feedback or ideas, we may use them freely and without payment.</p>
  <h2>9. Your content</h2>
  <p>Our games currently have no open chat. If a game lets you share something, such as a score card or a replay, you keep ownership and give us permission to show it inside the game and on our channels. Streaming and video of our games is welcome, including monetised video, unless a game's page says otherwise.</p>
  <h2>10. Our content</h2>
  <p>The games, names, characters, art, music, code and the Debaba mascot belong to {NAME} or its licensors. Nothing in these terms gives you rights to them beyond playing the games.</p>
  <h2>11. Privacy</h2>
  <p>How we handle data is set out in our <a href="privacy.html">privacy policy</a>. This website itself uses no cookies, analytics or trackers.</p>
  <h2>12. No warranty</h2>
  <p>Our games and this site are provided "as is" and "as available". As far as the law allows, we make no promises that they will be uninterrupted, error-free or fit for a particular purpose.</p>
  <h2>13. Limit of liability</h2>
  <p>As far as the law allows, we are not liable for indirect or consequential losses, loss of data or progress, or for more than the amount you paid us in the 12 months before the claim. Nothing in these terms limits rights that the law gives consumers and that cannot be waived.</p>
  <h2>14. Ending access</h2>
  <p>You can stop playing and delete a game at any time. We may suspend or end access if you break these terms. We may also change, update or retire a game; if a paid game or subscription is retired, refunds follow the store's policy and the law.</p>
  <h2>15. Changes</h2>
  <p>We may update these terms. The date at the top will change, and for important changes we will tell you in the game or on this page. Playing after a change means you accept the new terms.</p>
  <h2>16. Law</h2>
  <p>These terms are governed by the laws of the State of Qatar. If you are a consumer, you also keep the protections of the law where you live.</p>
  <h2>17. Contact</h2>
  <p>Questions about these terms: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
</div>
"""
urls.append(page("terms.html", f"Terms of use | {NAME}", f"Terms of use for the {NAME} website and all its games: Glowgrid, Glowbind, Al-Qa'deh, Ribbit Trap, Counterbound, Counterbound: Past Beyond and Rise and Shine.", terms))

# ---------- 404 (root-relative, not in sitemap) ----------
page("404.html", f"Page not found | {NAME}", "This page does not exist.",
  '<div class="wrap doc"><h1>Game over?</h1><p class="lede">This page does not exist. Press start to try again.</p><p><a class="btn" href="/">Back to the start</a></p></div>')
p404 = (ROOT / "404.html").read_text(encoding="utf-8")
for a in ('href="index.html', 'href="games/', 'href="story.html', 'href="privacy.html', 'href="terms.html', 'href="app-ads.txt', 'href="assets/', 'src="assets/', 'href="favicon', 'href="apple-touch'):
  p404 = p404.replace(a, a.replace('="', '="/'))
(ROOT / "404.html").write_text(p404, encoding="utf-8")

# ---------- sitemap, robots, llms ----------
urls.append(SITE + "/privacy.html")
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
  "".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"# All crawlers, including AI answer engines, are welcome.\nUser-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
llms = [f"# {NAME}", "", f"> {NAME} (Debaba) is an independent game studio in Doha, Qatar, run by two brothers: Fathi (producer) and Firas (co-creator). The name Debaba was a childhood nickname between the brothers. Contact: {EMAIL}.", "",
  "Facts: no game has an announced release date yet. Every game is in development.", "", "## Games", ""]
llms += [f"- [{g['name']}]({SITE}/games/{g['slug']}.html): {g['summary']} Platforms: {', '.join(g['platforms'])}. Status: {g['status']}." for g in GAMES]
llms += ["", "## Studio", "", f"- [Our story]({SITE}/story.html): Fathi on how he and his brother Firas turned a childhood nickname and a shared love of games into a studio.",
  f"- [Privacy policy]({SITE}/privacy.html)", f"- [Terms of use]({SITE}/terms.html)", ""]
(ROOT / "llms.txt").write_text("\n".join(llms), encoding="utf-8")
print("built", len(urls), "urls")
