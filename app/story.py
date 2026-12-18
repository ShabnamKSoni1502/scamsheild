"""Animated story for the Limitations tab, plus the top bar, sun/moon toggle and tab styling.
Pure HTML, CSS and inline SVG: no scripts and no libraries, so it works anywhere Gradio runs."""
from charts import load

N = 6

SHIELD_SM = ("<svg width='30' height='34' viewBox='0 0 64 72' aria-hidden='true'><path d='M32 3 6 13v20c0 18 11 30 26 36 "
             "15-6 26-18 26-36V13z' fill='#F4A71D'/><path d='M20 36l8 8 17-18' stroke='#1C1B4B' stroke-width='6' "
             "fill='none' stroke-linecap='round' stroke-linejoin='round'/></svg>")
BRAND_HTML = f"<div class='ss-brand'>{SHIELD_SM}<span>ScamShield</span></div>"

JS_RESTORE_V5 = (
    "() => { try { const t = localStorage.getItem('ss-theme'); "
    "if (t === 'dark') document.body.classList.add('dark'); "
    "else if (t === 'light') document.body.classList.remove('dark'); } catch (e) {} "
    "document.querySelectorAll('.ss-theme').forEach(b => { "
    "b.setAttribute('aria-label', 'Switch between light and dark mode'); "
    "b.setAttribute('title', 'Light or dark mode'); }); }")

SUN = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
       "<circle cx='16' cy='16' r='6' fill='%23F4A71D'/><g stroke='%23F4A71D' stroke-width='2.4' stroke-linecap='round'>"
       "<path d='M16 3v4M16 25v4M3 16h4M25 16h4M7 7l2.8 2.8M22.2 22.2L25 25M25 7l-2.8 2.8M9.8 22.2L7 25'/></g></svg>")
MOON = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
        "<path d='M24 19.5A10 10 0 1 1 12.5 8 8 8 0 0 0 24 19.5z' fill='%23C9C4FF'/>"
        "<circle cx='24' cy='8' r='1.4' fill='%23F4A71D'/><circle cx='28' cy='13' r='1' fill='%23F4A71D'/></svg>")

UI_CSS = """
/* top bar and icon theme toggle */
.ss-topbar { align-items: center !important; flex-wrap: nowrap !important; margin: 4px 0 !important; gap: 8px !important; }
.ss-brand-wrap { background: transparent !important; border: 0 !important; padding: 0 !important; flex: 1 1 auto; }
.ss-brand { display: flex; align-items: center; gap: 10px; font-family: 'Baloo 2', sans-serif; font-weight: 800; font-size: 1.4rem; color: var(--ss-ink); }
button.ss-theme {
  width: 48px !important; height: 48px !important; min-width: 48px !important; padding: 0 !important; border-radius: 50% !important;
  border: 1px solid var(--ss-line) !important; background-color: var(--ss-surface) !important; background-repeat: no-repeat !important;
  background-position: center !important; background-size: 28px !important; background-image: url("__SUN__") !important;
  color: transparent !important; font-size: 0 !important; text-indent: -9999px; overflow: hidden; white-space: nowrap;
  transition: transform .5s ease, box-shadow .3s ease;
}
.dark button.ss-theme { background-image: url("__MOON__") !important; }
button.ss-theme:hover { transform: rotate(35deg); box-shadow: 0 0 0 5px rgba(var(--ss-mark-rgb), .35); }
button.ss-theme:focus-visible { outline: 3px solid var(--ss-high); outline-offset: 2px; }

/* tabs */
.gradio-container button[role="tab"] { font-family: 'Baloo 2', sans-serif !important; font-weight: 700 !important; font-size: 1.05rem !important; color: var(--ss-muted) !important; }
.gradio-container button[role="tab"][aria-selected="true"] { color: var(--ss-ink) !important; border-color: var(--ss-marigold) !important; }

/* the shield stamps into place once on load */
.ss-hero svg { animation: ss-stampin .7s cubic-bezier(.2,1.4,.4,1) .15s both; transform-origin: center; }
@keyframes ss-stampin { from { transform: scale(1.8) rotate(-12deg); opacity: 0; } to { transform: none; opacity: 1; } }
@media (prefers-reduced-motion: reduce) { .ss-hero svg { animation: none; } }
""".replace("__SUN__", SUN).replace("__MOON__", MOON)

STORY_BASE_CSS = """
.ss-lim { max-width: 980px; color: var(--ss-body); }
.ss-lim h2 { margin: 24px 0 8px; font-family: 'Baloo 2', sans-serif; font-weight: 800; font-size: 1.6rem; color: var(--ss-ink); }
.ss-lim .ss-lead { margin: 0 0 14px; line-height: 1.6; max-width: 66ch; font-size: 1.05rem; color: var(--ss-muted); }

.ss-story { border: 1px solid var(--ss-line); background: var(--ss-surface); border-radius: 20px; overflow: hidden; }
.ss-story input { position: absolute !important; opacity: 0 !important; width: 1px !important; height: 1px !important; margin: 0 !important; pointer-events: none; }
.ss-sl { display: none; grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr); gap: 8px 26px; align-items: center; padding: 22px 24px 8px; }
.ss-art { background: #1C1B4B; border-radius: 16px; padding: 14px; }
.ss-art svg { width: 100%; height: auto; display: block; max-height: 300px; }
.ss-art svg * { transform-box: fill-box; }
.ss-copy .ss-step { font-size: .9rem; font-weight: 600; color: var(--ss-muted); }
.ss-copy h3 { margin: 4px 0 8px; font-family: 'Baloo 2', sans-serif; font-weight: 800; font-size: clamp(1.4rem, 3.4vw, 1.9rem); line-height: 1.15; color: var(--ss-ink); }
.ss-copy p { margin: 0 0 14px; line-height: 1.65; font-size: 1.05rem; }
.ss-btns { display: flex; flex-wrap: wrap; gap: 10px; }
.ss-btn { display: inline-flex !important; align-items: center; justify-content: center; min-height: 46px; padding: 0 22px !important; border-radius: 999px; font-weight: 600; cursor: pointer; user-select: none; }
.ss-next { background: var(--ss-marigold); color: #1C1B4B; }
.ss-prev { border: 2px solid var(--ss-line); color: var(--ss-ink); }
.ss-nav { display: flex; justify-content: center; align-items: center; gap: 10px; padding: 12px 0 18px; }
.ss-nav label { display: block !important; width: 14px; height: 14px; border-radius: 50%; background: var(--ss-line); cursor: pointer; transition: width .25s ease, background .25s ease; }

.a-drop { animation: ss-drop .8s cubic-bezier(.2,.9,.3,1) both; }
.a-pulse { transform-origin: center; animation: ss-pulse 1.4s ease-in-out infinite; }
.a-out { animation: ss-out 4.5s ease-in-out infinite; }
.a-in { animation: ss-in 4.5s ease-in-out infinite; }
.a-space { animation: ss-space 2.2s ease-in-out infinite alternate; }
.a-hl { transform-origin: left center; animation: ss-grow .5s ease-out both; }
.a-txt { animation: ss-ink .01s linear both; }
.a-fill { transform-origin: left center; animation: ss-grow 1.6s ease-out both; }
.a-fade { animation: ss-fadein .6s ease-out both; }
.a-pop { transform-origin: center; animation: ss-pop .5s cubic-bezier(.3,1.6,.5,1) both; }
.a-scan { animation: ss-scan 3.2s ease-in-out infinite alternate; }
.a-stamp { transform-origin: center; animation: ss-stamp .7s cubic-bezier(.2,1.4,.4,1) .5s both; }
.a-ptr { animation: ss-ptr 1.6s cubic-bezier(.3,1,.4,1) .4s both; }
.a-shake { transform-origin: center; animation: ss-shake 1.2s ease-in-out infinite; }
.a-through { animation: ss-through 3s ease-in-out infinite; }

@keyframes ss-drop { from { transform: translateY(-46px); opacity: 0; } to { transform: none; opacity: 1; } }
@keyframes ss-pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.22); } }
@keyframes ss-out { 0%, 35% { opacity: 1; } 50%, 90% { opacity: 0; } 100% { opacity: 1; } }
@keyframes ss-in { 0%, 35% { opacity: 0; } 50%, 90% { opacity: 1; } 100% { opacity: 0; } }
@keyframes ss-space { from { letter-spacing: 22px; } to { letter-spacing: 0; } }
@keyframes ss-grow { from { transform: scaleX(0); } to { transform: scaleX(var(--to, 1)); } }
@keyframes ss-ink { to { fill: #1C1B4B; } }
@keyframes ss-fadein { from { opacity: 0; } to { opacity: 1; } }
@keyframes ss-pop { from { transform: scale(0); opacity: 0; } to { transform: scale(1); opacity: 1; } }
@keyframes ss-scan { from { transform: translateX(0); } to { transform: translateX(230px); } }
@keyframes ss-stamp { 0% { transform: scale(3) rotate(-24deg); opacity: 0; } 60% { transform: scale(.92) rotate(-6deg); opacity: 1; } 100% { transform: scale(1) rotate(-6deg); opacity: 1; } }
@keyframes ss-ptr { from { transform: translateX(0); } to { transform: translateX(var(--x, 200px)); } }
@keyframes ss-shake { 0%, 100% { transform: translateX(0); } 20% { transform: translateX(-4px); } 40% { transform: translateX(4px); } 60% { transform: translateX(-3px); } 80% { transform: translateX(3px); } }
@keyframes ss-through { 0% { transform: translateX(-40px); opacity: 0; } 15% { opacity: 1; } 70% { transform: translateX(70px); opacity: 1; } 100% { transform: translateX(70px); opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .ss-art svg * { animation: none !important; } .a-out { display: none; } }

.ss-glance { display: grid; grid-template-columns: 1fr 1fr; gap: 0 36px; }
.ss-glance h3 { margin: 14px 0 6px; font-family: 'Baloo 2', sans-serif; font-weight: 700; font-size: 1.2rem; color: var(--ss-ink); }
.ss-list { list-style: none; margin: 0; padding: 0; }
.ss-list li { position: relative; padding: 9px 0 9px 36px; border-top: 1px solid var(--ss-line); line-height: 1.5; }
.ss-list li::before { position: absolute; left: 0; top: 9px; width: 24px; height: 24px; border-radius: 50%; text-align: center; line-height: 24px; font-weight: 700; font-size: .9rem; }
.ss-list.ok li::before { content: "\\2713"; background: rgba(var(--ss-low-rgb), .16); color: var(--ss-low); }
.ss-list.no li::before { content: "\\2715"; background: rgba(var(--ss-high-rgb), .14); color: var(--ss-high); }

.ss-help { display: flex; gap: 16px; align-items: center; margin: 22px 0 10px; padding: 16px 18px; border-left: 8px solid var(--ss-high); background: rgba(var(--ss-high-rgb), .09); border-radius: 6px; }
.ss-help svg { flex: none; }
.ss-help .ss-help-t { font-family: 'Baloo 2', sans-serif; font-weight: 800; font-size: 1.25rem; color: var(--ss-ink); }
.ss-help p { margin: 2px 0 0; line-height: 1.55; }
.ss-help b { font-family: 'Baloo 2', sans-serif; font-size: 1.3rem; color: var(--ss-high); }
.ss-priv { margin: 12px 0 4px; color: var(--ss-muted); line-height: 1.55; max-width: 70ch; }

@media (max-width: 760px) {
  .ss-sl { grid-template-columns: 1fr; padding: 16px 16px 6px; }
  .ss-glance { grid-template-columns: 1fr; }
  .ss-help { flex-direction: column; align-items: flex-start; }
}
"""


def _slide_rules():
    rules = []
    for i in range(1, N + 1):
        rules.append(f"#ss-st{i}:checked ~ .ss-slides .sl{i} {{ display: grid; }}")
        rules.append(f"#ss-st{i}:checked ~ .ss-nav .d{i} {{ background: var(--ss-marigold); width: 34px; border-radius: 7px; }}")
        rules.append(f"#ss-st{i}:focus-visible ~ .ss-nav .d{i} {{ outline: 3px solid var(--ss-high); outline-offset: 3px; }}")
    return "\n".join(rules)


STORY_CSS = UI_CSS + STORY_BASE_CSS + _slide_rules()

# ---------- Scenes (inline SVG, light shapes on indigo) ----------
F = "font-family='Baloo 2,sans-serif'"
H = "font-family='Hind,sans-serif'"

SCENE1 = """<svg viewBox='0 0 360 240' role='img' aria-label='A suspicious message arrives on a phone'>
<rect x='110' y='14' width='140' height='212' rx='22' fill='#2B2A6B' stroke='#8F8FD6' stroke-width='3'/>
<rect x='122' y='40' width='116' height='160' rx='10' fill='#14133A'/>
<g class='a-drop'><rect x='128' y='56' width='104' height='62' rx='12' fill='#E7EAF4'/>
<rect x='138' y='68' width='72' height='7' rx='3.5' fill='#8A90B0'/><rect x='138' y='82' width='84' height='7' rx='3.5' fill='#8A90B0'/>
<rect x='138' y='96' width='52' height='7' rx='3.5' fill='#C62F2A'/></g>
<g class='a-drop' style='animation-delay:.9s'><rect x='128' y='128' width='78' height='36' rx='12' fill='#E7EAF4'/>
<rect x='138' y='140' width='58' height='7' rx='3.5' fill='#C62F2A'/><rect x='138' y='152' width='36' height='6' rx='3' fill='#8A90B0'/></g>
<g class='a-pulse'><circle cx='238' cy='50' r='13' fill='#C62F2A'/>
<text x='238' y='56' text-anchor='middle' font-size='16' font-weight='800' fill='#fff' __F__>2</text></g>
</svg>""".replace("__F__", F)

SCENE2 = """<svg viewBox='0 0 360 240' role='img' aria-label='Look-alike and spaced-out letters turned back into plain text'>
<text class='a-out' x='180' y='96' text-anchor='middle' font-size='72' font-weight='800' fill='#FF9FAE' __F__>&#x41A;YC</text>
<text class='a-in' x='180' y='96' text-anchor='middle' font-size='72' font-weight='800' fill='#6BEBD6' __F__>KYC</text>
<text class='a-out' x='180' y='128' text-anchor='middle' font-size='15' fill='#FFC8D2' __H__>first letter is Cyrillic, not K</text>
<text class='a-in' x='180' y='128' text-anchor='middle' font-size='15' fill='#B5F3E7' __H__>plain text again</text>
<text class='a-space' x='180' y='196' text-anchor='middle' font-size='44' font-weight='800' fill='#FFD35C' __F__>K Y C</text>
<text x='180' y='224' text-anchor='middle' font-size='14' fill='#D6D8F0' __H__>spaced-out letters are joined back up</text>
</svg>""".replace("__F__", F).replace("__H__", H)


def _chip(x, y, w, label, delay=None):
    hl, cls = "", ""
    if delay is not None:
        hl = (f"<rect class='a-hl' style='animation-delay:{delay}s' x='{x}' y='{y}' width='{w}' height='34' rx='10' "
              "fill='#F4A71D'/>")
        cls = f" class='a-txt' style='animation-delay:{delay}s'"
    return (f"<rect x='{x}' y='{y}' width='{w}' height='34' rx='10' fill='#2B2A6B'/>{hl}"
            f"<text{cls} x='{x + w / 2}' y='{y + 23}' text-anchor='middle' font-size='17' font-weight='600' fill='#fff' {H}>"
            f"{label}</text>")


SCENE3 = ("<svg viewBox='0 0 360 240' role='img' aria-label='The words that raise the score light up one by one'>"
          + _chip(20, 40, 50, "Your") + _chip(78, 40, 56, "KYC", .4) + _chip(142, 40, 92, "expires", .9)
          + _chip(242, 40, 78, "today", 1.4) + _chip(20, 88, 66, "click", 1.9) + _chip(94, 88, 48, "the")
          + _chip(150, 88, 58, "link") + _chip(216, 88, 62, "now", 2.4)
          + "<rect x='20' y='156' width='320' height='14' rx='7' fill='#2B2A6B'/>"
          + "<rect class='a-fill' style='--to:.82;animation-delay:3s' x='20' y='156' width='320' height='14' rx='7' fill='#FF6B81'/>"
          + f"<text class='a-fade' style='animation-delay:4.4s' x='180' y='204' text-anchor='middle' font-size='20' "
            f"font-weight='800' fill='#FFC8D2' {F}>Risk score 82 of 100</text></svg>")


def _pill(x, y, w, text, color, delay):
    return (f"<g class='a-pop' style='animation-delay:{delay}s'><rect x='{x}' y='{y}' width='{w}' height='30' rx='15' "
            f"fill='none' stroke='{color}' stroke-width='2.5'/><text x='{x + w / 2}' y='{y + 20}' text-anchor='middle' "
            f"font-size='14' font-weight='600' fill='{color}' {H}>{text}</text></g>")


SCENE4 = ("<svg viewBox='0 0 360 240' role='img' aria-label='A web address is checked for warning signs'>"
          "<rect x='16' y='28' width='328' height='46' rx='23' fill='#E7EAF4'/>"
          f"<text x='36' y='57' font-size='14.5' font-weight='600' fill='#1C1B4B' {H}>sbi-kyc-update.example-secure.com</text>"
          "<g class='a-scan'><circle cx='40' cy='51' r='20' fill='none' stroke='#F4A71D' stroke-width='5'/>"
          "<path d='M55 66l16 16' stroke='#F4A71D' stroke-width='6' stroke-linecap='round'/></g>"
          + _pill(20, 104, 150, "Many hyphens", "#FF9FAE", .6) + _pill(180, 104, 160, "&#8216;kyc&#8217; in the name", "#FF9FAE", 1.2)
          + _pill(20, 146, 214, "Not a well-known site", "#FF9FAE", 1.8)
          + _pill(20, 188, 270, "Short link hides the destination", "#FFD35C", 2.4) + "</svg>")

SCENE5 = ("<svg viewBox='0 0 360 240' role='img' aria-label='A verdict stamp lands on the message and the risk meter moves'>"
          "<rect x='30' y='20' width='300' height='96' rx='18' fill='#E7EAF4'/>"
          "<rect x='46' y='36' width='200' height='8' rx='4' fill='#8A90B0'/><rect x='46' y='54' width='240' height='8' rx='4' fill='#8A90B0'/>"
          "<rect x='46' y='72' width='150' height='8' rx='4' fill='#C62F2A'/>"
          "<g class='a-stamp'><rect x='92' y='48' width='176' height='48' rx='9' fill='#14133A' stroke='#FF6B81' stroke-width='5'/>"
          f"<text x='180' y='81' text-anchor='middle' font-size='25' font-weight='800' fill='#FF6B81' {F}>Likely a scam</text></g>"
          "<clipPath id='ss-clip'><rect x='30' y='150' width='300' height='14' rx='7'/></clipPath>"
          "<g clip-path='url(#ss-clip)'><rect x='30' y='150' width='135' height='14' fill='#2FBF71'/>"
          "<rect x='165' y='150' width='90' height='14' fill='#FFB300'/><rect x='255' y='150' width='75' height='14' fill='#FF4D6D'/></g>"
          "<g class='a-ptr' style='--x:246px'><rect x='27' y='142' width='7' height='30' rx='3.5' fill='#fff'/></g>"
          f"<text x='97' y='192' text-anchor='middle' font-size='13' fill='#AEB3D9' {H}>Low</text>"
          f"<text x='210' y='192' text-anchor='middle' font-size='13' fill='#AEB3D9' {H}>Unsure</text>"
          f"<text x='292' y='192' text-anchor='middle' font-size='13' fill='#AEB3D9' {H}>High</text>"
          f"<text class='a-fade' style='animation-delay:1.6s' x='180' y='222' text-anchor='middle' font-size='19' "
          f"font-weight='800' fill='#fff' {F}>Risk score 82 of 100</text></svg>")

SCENE6 = ("<svg viewBox='0 0 360 240' role='img' aria-label='Three ways ScamShield can be wrong'>"
          "<rect x='14' y='56' width='92' height='60' rx='12' fill='#E7EAF4'/>"
          "<rect x='24' y='70' width='60' height='7' rx='3.5' fill='#8A90B0'/><rect x='24' y='84' width='70' height='7' rx='3.5' fill='#8A90B0'/>"
          "<rect x='24' y='98' width='40' height='7' rx='3.5' fill='#2FBF71'/>"
          f"<g class='a-shake'><circle cx='100' cy='54' r='15' fill='#C62F2A'/><text x='100' y='62' text-anchor='middle' "
          f"font-size='22' font-weight='800' fill='#fff' {F}>!</text></g>"
          f"<text x='60' y='146' text-anchor='middle' font-size='13.5' font-weight='600' fill='#fff' {H}>Genuine alert</text>"
          f"<text x='60' y='164' text-anchor='middle' font-size='13' fill='#D6D8F0' {H}>flagged by mistake</text>"
          "<rect x='178' y='40' width='4' height='92' rx='2' fill='#19D3B5'/>"
          "<g class='a-through'><rect x='132' y='62' width='72' height='48' rx='12' fill='#E7EAF4'/>"
          "<rect x='142' y='76' width='50' height='7' rx='3.5' fill='#C62F2A'/><rect x='142' y='90' width='34' height='7' rx='3.5' fill='#8A90B0'/></g>"
          f"<text x='180' y='146' text-anchor='middle' font-size='13.5' font-weight='600' fill='#fff' {H}>Scam, no link</text>"
          f"<text x='180' y='164' text-anchor='middle' font-size='13' fill='#D6D8F0' {H}>slips past</text>"
          "<rect x='254' y='56' width='92' height='60' rx='12' fill='#E7EAF4'/>"
          f"<g class='a-pulse'><text x='300' y='101' text-anchor='middle' font-size='44' font-weight='800' fill='#6A3DF0' {F}>?</text></g>"
          f"<text x='300' y='146' text-anchor='middle' font-size='13.5' font-weight='600' fill='#fff' {H}>A new trick</text>"
          f"<text x='300' y='164' text-anchor='middle' font-size='13' fill='#D6D8F0' {H}>never seen before</text></svg>")

PHONE_ICON = ("<svg width='46' height='46' viewBox='0 0 24 24' aria-hidden='true'><circle cx='12' cy='12' r='12' fill='#C62F2A'/>"
              "<path d='M8.2 6.5c.5-.5 1.3-.5 1.7.1l1 1.5c.3.5.2 1.1-.2 1.5l-.6.6c.8 1.5 2 2.7 3.5 3.5l.6-.6c.4-.4 1-.5 1.5-.2l1.5 1c"
              ".6.4.6 1.2.1 1.7l-.8.9c-.6.6-1.5.8-2.3.5-3.2-1.2-5.7-3.7-6.9-6.9-.3-.8-.1-1.7.5-2.3z' fill='#fff'/></svg>")

CAN = ["Read English, Hindi and Hinglish messages.",
       "Recognise common Indian scams: KYC and account blocks, bill cut-offs, lotteries, fake jobs, refunds, UPI requests, parcels and loans.",
       "Show which words and warning signs raised the score.",
       "Check links for suspicious addresses and hidden destinations.",
       "Say it is not sure, instead of forcing a yes or no."]
CANT = ["Read pictures, screenshots, QR codes, voice calls or attachments.",
        "Tell you whether a bank, company or phone number is real.",
        "Recognise brand-new scam styles it has never seen.",
        "Give a probability. The score ranks messages; it is not calibrated.",
        "Replace your judgement. It is a second opinion, never a guarantee."]


def _numbers():
    fp, linkless, clean = 12, 80, 98
    try:
        v2 = load("sms_v2.json")
        if v2:
            fp = round(v2["india_weight_5"]["india_test"]["false_positive_rate"] * 100)
        adv = load("adversarial.json")
        if adv:
            linkless = round(adv["links and phone numbers removed"]["recall_with_normalisation"] * 100)
            clean = round(adv["clean (no attack)"]["recall_no_normalisation"] * 100)
    except (KeyError, TypeError):
        pass
    return fp, linkless, clean


def _slide(i, title, body, art):
    prev = f"<label class='ss-btn ss-prev' for='ss-st{i - 1}'>Back</label>" if i > 1 else ""
    target, text = (i + 1, "Next") if i < N else (1, "Start again")
    return (f"<section class='ss-sl sl{i}'><div class='ss-art'>{art}</div><div class='ss-copy'>"
            f"<div class='ss-step'>Step {i} of {N}</div><h3>{title}</h3><p>{body}</p>"
            f"<div class='ss-btns'>{prev}<label class='ss-btn ss-next' for='ss-st{target}'>{text}</label></div></div></section>")


def _list(items, cls):
    return f"<ul class='ss-list {cls}'>" + "".join(f"<li>{t}</li>" for t in items) + "</ul>"


def story_html():
    fp, linkless, clean = _numbers()
    slides = [
        ("A message lands",
         "Something urgent shows up: your account will close today, click here. Scammers want you to act before you think. "
         "ScamShield gives you a calm second opinion first.", SCENE1),
        ("First, the disguises come off",
         "Scammers swap letters for look-alikes (a Cyrillic К instead of K), hide invisible characters, or space words out. "
         "We turn the message back into plain text before reading it.", SCENE2),
        ("Then it reads the message",
         "A small model learned from thousands of messages which words and patterns scams use. To explain its score, we "
         "remove each word in turn and see how much the score drops. The words that matter most light up.", SCENE3),
        ("Links get their own check",
         "We look at the web address itself: many hyphens, words like KYC in the name, a hidden destination behind a short "
         "link. Very popular sites get a pass. Link shorteners and free hosting sites never do.", SCENE4),
        ("You get a verdict and a next step",
         "A stamp, a risk meter and plain steps. The meter has an unsure zone on purpose: when the signs are mixed, "
         "ScamShield says so instead of guessing. Under Advanced you can make the check stricter or looser.", SCENE5),
        ("Where it can be wrong",
         f"About {fp} in 100 genuine messages, like bank alerts and OTPs, get a false alarm. Scams with no link or phone "
         f"number are caught {linkless}% of the time, against {clean}% when they have them. Brand-new tricks can slip "
         "through. Treat ScamShield as a second opinion.", SCENE6),
    ]
    radios = "".join(f"<input type='radio' name='ss-story' id='ss-st{i}' aria-label='Step {i}'"
                     f"{' checked' if i == 1 else ''}>" for i in range(1, N + 1))
    body = "".join(_slide(i + 1, *s) for i, s in enumerate(slides))
    dots = "".join(f"<label class='d{i}' for='ss-st{i}' aria-label='Go to step {i}'></label>" for i in range(1, N + 1))
    return (
        "<div class='ss-lim'>"
        "<h2>How ScamShield thinks, and where it can be wrong</h2>"
        "<p class='ss-lead'>Six short steps. Press Next, or tap a dot, to move through the story.</p>"
        f"<div class='ss-story'>{radios}<div class='ss-slides'>{body}</div><div class='ss-nav'>{dots}</div></div>"
        "<h2>At a glance</h2>"
        f"<div class='ss-glance'><div><h3>What it can do</h3>{_list(CAN, 'ok')}</div>"
        f"<div><h3>What it can't do</h3>{_list(CANT, 'no')}</div></div>"
        f"<div class='ss-help'>{PHONE_ICON}<div><div class='ss-help-t'>Think you have been scammed?</div>"
        "<p>Call <b>1930</b>, the national cyber-crime helpline, and report at cybercrime.gov.in. "
        "Tell your bank straight away.</p></div></div>"
        "<p class='ss-priv'>Privacy: this app does not store the messages you paste. The host's own server logs are outside "
        "my control, so do not paste real personal details, OTPs or account numbers. The WhatsApp warning button sends a "
        "fixed text, not your message.</p></div>")