"""ScamShield web app (Gradio), friendly responsive design. Run from the project root:  python app/app.py"""
import html
import inspect
import sys
from pathlib import Path
from urllib.parse import quote

import gradio as gr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scamshield import analyze  # noqa: E402
from charts import CHART_CSS, results_html, tables_markdown  # noqa: E402
from story import BRAND_HTML, JS_RESTORE_V5, STORY_CSS, story_html  # noqa: E402
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&family=Hind:wght@400;500;600&display=swap');

:root {
  --ss-bg:#F1F3F9; --ss-surface:#FFFFFF; --ss-ink:#1C1B4B; --ss-body:#2A2E45; --ss-muted:#5B6180; --ss-line:#DADEEA;
  --ss-bubble:#E7EAF4; --ss-marigold:#F4A71D; --ss-mark-rgb:244,167,29;
  --ss-low:#1E7F4F; --ss-unsure:#8F5C00; --ss-high:#C62F2A;
  --ss-low-rgb:30,127,79; --ss-unsure-rgb:185,119,0; --ss-high-rgb:198,47,42;
}
.dark {
  --ss-bg:#0F1222; --ss-surface:#181C33; --ss-ink:#F2F3FA; --ss-body:#D9DCEC; --ss-muted:#A3A9C6; --ss-line:#2B3150;
  --ss-bubble:#242A45;
  --ss-low:#4CC38A; --ss-unsure:#E3A72F; --ss-high:#F0605A;
  --ss-low-rgb:76,195,138; --ss-unsure-rgb:227,167,47; --ss-high-rgb:240,96,90;
}

body, .gradio-container { background: var(--ss-bg) !important; }
.gradio-container {
  max-width: 1080px !important; margin: 0 auto !important; color: var(--ss-body);
  font-family: 'Hind', system-ui, sans-serif !important;
}
.gradio-container textarea, .gradio-container input { font-size: 16px !important; }
footer { display: none !important; }

.ss-themebar { justify-content: flex-end !important; margin: 4px 0 0 !important; }
.ss-theme { max-width: 240px; min-height: 40px; }

/* hero */
.ss-hero { display:flex; gap:20px; align-items:center; background:#1C1B4B; color:#fff; border-radius:20px; padding:26px 28px; margin:6px 0 14px; }
.ss-hero svg { flex:none; }
.ss-hero h1 { margin:0 0 8px; font-family:'Baloo 2',sans-serif; font-weight:800; font-size:clamp(1.7rem,5vw,2.6rem); line-height:1.1; color:#fff; }
.ss-hero p { margin:0 0 6px; max-width:54ch; font-size:1.08rem; line-height:1.5; color:#D6D8F0; }
.ss-hero .ss-trust { color:#F4A71D; font-weight:600; font-size:.98rem; margin:8px 0 0; }

/* input panel */
.ss-panel { background:var(--ss-surface) !important; border:1px solid var(--ss-line) !important; border-radius:18px !important; padding:18px !important; }
.ss-h { margin:0 0 8px; font-family:'Baloo 2',sans-serif; font-weight:700; font-size:1.25rem; color:var(--ss-ink); }
.ss-go { min-height:52px; font-weight:600; font-size:1.05rem !important; background:var(--ss-marigold) !important; color:#1C1B4B !important; border:0 !important; }
.ss-clear { min-height:52px; }
.ss-go:focus-visible, .ss-chip:focus-visible, .ss-clear:focus-visible, .ss-theme:focus-visible { outline:3px solid var(--ss-high); outline-offset:2px; }
.ss-chips { flex-wrap:wrap !important; gap:8px !important; }
.ss-chip { min-height:44px; flex:0 1 auto !important; min-width:0 !important; }
.ss-hint { margin:6px 0 2px; font-size:.95rem; color:var(--ss-muted); }

.ss-empty { padding:28px 22px; border:2px dashed var(--ss-line); border-radius:18px; color:var(--ss-muted); line-height:1.6; font-size:1.05rem; background:var(--ss-surface); }
.ss-empty b { color:var(--ss-ink); font-family:'Baloo 2',sans-serif; font-size:1.2rem; }

/* result */
.ss-result { border:1px solid var(--ss-line); background:var(--ss-surface); border-radius:18px; overflow:hidden; color:var(--ss-body); }
.ss-high { --ss-c:var(--ss-high); --ss-c-rgb:var(--ss-high-rgb); }
.ss-unsure { --ss-c:var(--ss-unsure); --ss-c-rgb:var(--ss-unsure-rgb); }
.ss-low { --ss-c:var(--ss-low); --ss-c-rgb:var(--ss-low-rgb); }

.ss-stage { position:relative; padding:30px 20px 6px; }
.ss-stamp { position:absolute; top:6px; right:18px; transform:rotate(-5deg); font-family:'Baloo 2',sans-serif; font-weight:800; font-size:1.15rem; line-height:1;
  color:var(--ss-c); background:var(--ss-surface); border:3px solid var(--ss-c); outline:2px solid var(--ss-c); outline-offset:3px; border-radius:8px; padding:8px 14px; }
.ss-bubble { background:var(--ss-bubble); border-radius:20px 20px 20px 5px; padding:24px 18px 14px; line-height:1.75; font-size:1.08rem; overflow-wrap:anywhere; color:var(--ss-ink); }
mark.ss-mark { background:rgba(var(--ss-mark-rgb), var(--a)); color:inherit; border-radius:4px; padding:1px 3px; box-shadow:0 2px 0 rgba(var(--ss-mark-rgb), .9); }
.ss-legend { margin:8px 2px 0; font-size:.9rem; color:var(--ss-muted); }

.ss-verdict { margin:12px 20px 0; padding:14px 16px; border-left:8px solid var(--ss-c); background:rgba(var(--ss-c-rgb), .09); border-radius:6px; }
.ss-verdict h2 { margin:0; font-family:'Baloo 2',sans-serif; font-weight:800; font-size:clamp(1.4rem,4vw,1.8rem); line-height:1.15; color:var(--ss-c); }
.ss-verdict p { margin:6px 0 0; font-size:1.05rem; line-height:1.5; }

.ss-gauge { padding:16px 20px 2px; }
.ss-track { position:relative; display:flex; height:12px; border-radius:6px; overflow:hidden; }
.ss-track .z-low { background:rgba(var(--ss-low-rgb), .38); }
.ss-track .z-unsure { background:rgba(var(--ss-unsure-rgb), .42); }
.ss-track .z-high { background:rgba(var(--ss-high-rgb), .42); }
.ss-ptr { position:absolute; top:-5px; width:4px; height:22px; border-radius:2px; transform:translateX(-50%); background:var(--ss-ink); box-shadow:0 0 0 2px var(--ss-surface); }
.ss-scale { display:flex; margin-top:8px; font-size:.82rem; color:var(--ss-muted); }
.ss-scale span { overflow:hidden; white-space:nowrap; }
.ss-score { margin:8px 0 10px; font-size:.9rem; color:var(--ss-muted); }

.ss-sec { padding:14px 20px; border-top:1px solid var(--ss-line); }
.ss-sec h3 { margin:0 0 6px; font-family:'Baloo 2',sans-serif; font-weight:700; font-size:1.15rem; color:var(--ss-ink); }
.ss-sec p { margin:0; line-height:1.6; }
.ss-sec ul { margin:0; padding-left:1.15rem; line-height:1.65; }
.ss-steps { list-style:none; padding:0 !important; margin:0 0 8px !important; }
.ss-steps li { position:relative; padding:6px 0 6px 34px; }
.ss-steps li::before { content:"\\2713"; position:absolute; left:0; top:6px; width:24px; height:24px; border-radius:50%; background:rgba(var(--ss-c-rgb), .16); color:var(--ss-c); font-weight:700; text-align:center; line-height:24px; font-size:.9rem; }
.ss-link { padding:8px 0; }
.ss-link + .ss-link { border-top:1px solid var(--ss-line); }
.ss-link b { overflow-wrap:anywhere; color:var(--ss-ink); }
.ss-muted { color:var(--ss-muted); font-size:.92rem; }
.ss-share { display:inline-flex; align-items:center; gap:8px; min-height:46px; margin-top:6px; padding:0 18px; border-radius:999px; background:#25D366; color:#0B3D1E !important; font-weight:600; text-decoration:none !important; }
.ss-share:focus-visible { outline:3px solid var(--ss-ink); outline-offset:2px; }
.ss-foot { padding:12px 20px; border-top:1px solid var(--ss-line); font-size:.84rem; color:var(--ss-muted); }

.ss-doc table { display:block; max-width:100%; overflow-x:auto; }
.ss-doc { max-width:78ch; line-height:1.65; }
.ss-doc h2, .ss-doc h3 { font-family:'Baloo 2',sans-serif; color:var(--ss-ink); }

@media (max-width:640px) {
  .ss-hero { flex-direction:column; align-items:flex-start; padding:22px 18px; }
  .ss-stage, .ss-sec, .ss-gauge, .ss-foot { padding-left:14px; padding-right:14px; }
  .ss-verdict { margin-left:14px; margin-right:14px; }
  .ss-stamp { right:10px; font-size:1rem; }
}
""" + CHART_CSS + STORY_CSS

THEME = gr.themes.Base(
    primary_hue="slate", neutral_hue="slate", radius_size=gr.themes.sizes.radius_md,
    font=[gr.themes.GoogleFont("Hind"), "ui-sans-serif", "system-ui", "sans-serif"])

JS_TOGGLE = ("() => { const d = document.body.classList.toggle('dark'); "
             "try { localStorage.setItem('ss-theme', d ? 'dark' : 'light'); } catch (e) {} }")
JS_RESTORE = ("() => { try { const t = localStorage.getItem('ss-theme'); "
              "if (t === 'dark') document.body.classList.add('dark'); "
              "else if (t === 'light') document.body.classList.remove('dark'); } catch (e) {} }")

# ---------- Text: English and Hindi ----------
UI = {
    "en": {
        "stamp": {"high": "Likely a scam", "unsure": "Be careful", "low": "No strong signs"},
        "title": {"high": "Likely a scam", "unsure": "Not sure, so be careful", "low": "No strong scam signs"},
        "sub": {"high": "Don't click, reply or call. See what to do below.",
                "unsure": "Some signs of a scam, but not enough to be certain. Check with the sender through an official channel.",
                "low": "This does not prove the message is safe. If it asks for money, a code or a login, stop and check first."},
        "what": "What to do", "looks": "Looks like", "why": "Why we think so", "flags": "Warning signs found",
        "links": "Links", "notes": "Notes", "legend": "Highlighted words are what made the checker suspicious.",
        "zones": ("Low", "Unsure", "High"),
        "meter": "Risk score <b>{n} of 100</b>. It ranks messages and is not a probability. Zones follow your threshold ({t:.2f}).",
        "link_risk": "Link risk {n} of 100.",
        "share": "Warn family on WhatsApp",
        "share_msg": "Warning: a message I received looks like a scam (checked with ScamShield). Don't click its links or share any OTP, PIN or card number. Report scams on 1930.",
        "steps": ["Don't click any link in the message.", "Don't share any OTP, PIN or card number.",
                  "Check with the company through its official app, or the number printed on your card or bill."],
        "foot": "Research demo, not a security product. It can be wrong. When in doubt, contact the sender through an official channel.",
        "empty": "<b>Paste a message or link, then press Check this message.</b><br>You will see whether it looks like a scam, "
                 "which words and signs gave it away, and what to do next. No message handy? Try one of the examples.",
        "cant": "Can't check that yet.", "allow": "One of the 10,000 most-visited domains, so treated as lower risk.",
        "nosign": "No specific warning sign in the address itself.",
    },
    "hi": {
        "stamp": {"high": "स्कैम लगता है", "unsure": "सावधान रहें", "low": "कोई बड़ा संकेत नहीं"},
        "title": {"high": "यह स्कैम लग रहा है", "unsure": "पक्का नहीं है, सावधान रहें", "low": "स्कैम के कोई बड़े संकेत नहीं"},
        "sub": {"high": "लिंक पर क्लिक न करें, जवाब न दें और कॉल न करें। नीचे देखें कि क्या करना है।",
                "unsure": "स्कैम के कुछ संकेत हैं, पर पक्के तौर पर नहीं कह सकते। भेजने वाले से आधिकारिक माध्यम से पूछकर जांच लें।",
                "low": "इसका मतलब यह नहीं कि संदेश पूरी तरह सुरक्षित है। अगर इसमें पैसे, कोड या लॉगिन मांगा गया है, तो रुकें और पहले जांच लें।"},
        "what": "अब क्या करें", "looks": "यह लगता है", "why": "ऐसा क्यों लगा", "flags": "खतरे के संकेत",
        "links": "लिंक", "notes": "ध्यान दें", "legend": "रंगीन शब्दों की वजह से जांच में शक बढ़ा।",
        "zones": ("कम", "पक्का नहीं", "ज्यादा"),
        "meter": "जोखिम स्कोर <b>{n}/100</b>। यह संदेशों को क्रम में रखता है, संभावना नहीं बताता। ज़ोन आपकी सीमा ({t:.2f}) के हिसाब से बदलते हैं।",
        "link_risk": "लिंक का जोखिम {n}/100।",
        "share": "व्हाट्सएप पर परिवार को चेतावनी भेजें",
        "share_msg": "चेतावनी: मुझे जो संदेश मिला वह स्कैम जैसा लगता है (ScamShield से जांचा)। उसके लिंक पर क्लिक न करें और कोई OTP, पिन या कार्ड नंबर साझा न करें। स्कैम की शिकायत 1930 पर करें।",
        "steps": ["संदेश में दिए किसी भी लिंक पर क्लिक न करें।", "कोई भी OTP, पिन या कार्ड नंबर साझा न करें।",
                  "कंपनी के आधिकारिक ऐप या अपने कार्ड/बिल पर छपे नंबर से जांच करें।"],
        "foot": "यह एक शोध डेमो है, सुरक्षा उत्पाद नहीं। इसमें गलती हो सकती है। शक होने पर भेजने वाले से आधिकारिक माध्यम से संपर्क करें।",
        "empty": "<b>कोई संदेश या लिंक पेस्ट करें, फिर \"जांचें\" दबाएं।</b><br>आपको दिखेगा कि यह स्कैम जैसा है या नहीं, "
                 "किन शब्दों और संकेतों से पता चला, और आगे क्या करना है। कोई संदेश न हो तो नीचे दिया कोई उदाहरण आज़माएं।",
        "cant": "अभी जांच नहीं हो सकी।", "allow": "यह सबसे ज्यादा देखी जाने वाली 10,000 वेबसाइटों में है, इसलिए कम जोखिम माना गया।",
        "nosign": "पते में कोई खास खतरे का संकेत नहीं मिला।",
    },
}

HI = {
    "Asks you to hand over a secret code or card detail (OTP, PIN, CVV)": "OTP, पिन या सीवीवी जैसा गुप्त कोड या कार्ड की जानकारी मांगता है",
    "Asks you to pay a fee, tax or deposit to receive money or a prize": "पैसे या इनाम पाने के लिए फीस, टैक्स या जमा राशि मांगता है",
    "Threatens to block, cut off or arrest you unless you act fast": "जल्दी न करने पर ब्लॉक, कनेक्शन कटने या गिरफ्तारी की धमकी देता है",
    "Asks you to call or WhatsApp a mobile number": "किसी मोबाइल नंबर पर कॉल या व्हाट्सएप करने को कहता है",
    "Promises a prize, bonus or guaranteed returns you never asked for": "बिना मांगे इनाम, बोनस या पक्के मुनाफे का वादा करता है",
    "Asks you to install an app or scan a QR code": "कोई ऐप इंस्टॉल करने या क्यूआर कोड स्कैन करने को कहता है",
    "Claims to be police, a court or a government officer": "खुद को पुलिस, कोर्ट या सरकारी अधिकारी बताता है",
    "Contains a link to a website that is not a well-known domain": "ऐसी वेबसाइट का लिंक है जो जानी-पहचानी नहीं है",
    "Uses a link shortener, which hides where the link really goes": "छोटा किया हुआ लिंक है, जिससे असली वेबसाइट छिप जाती है",
    "KYC / account-block scam": "केवाईसी / खाता बंद होने का स्कैम",
    "Electricity / utility cut-off scam": "बिजली / बिल कटने का स्कैम",
    "Lottery / prize scam": "लॉटरी / इनाम का स्कैम",
    "Fake job / task scam": "फर्जी नौकरी / टास्क का स्कैम",
    "Refund / cashback scam": "रिफंड / कैशबैक का स्कैम",
    "UPI collect / wrong-payment scam": "यूपीआई कलेक्ट / गलत पेमेंट का स्कैम",
    "Parcel / customs-fee scam": "पार्सल / कस्टम फीस का स्कैम",
    "Instant-loan scam": "तुरंत लोन का स्कैम",
    "SIM / telecom disconnection scam": "सिम / नंबर बंद होने का स्कैम",
    "Impersonation (police, officials, relatives)": "पुलिस / अधिकारी / रिश्तेदार बनकर ठगी",
    "Investment / guaranteed-returns scam": "निवेश / पक्के मुनाफे का स्कैम",
    "Account-takeover / login scam": "अकाउंट हैक / लॉगिन का स्कैम",
    "the address is a raw IP number, not a name": "पता नाम की जगह सिर्फ आईपी नंबर है",
    "contains '@', which can hide the real destination": "'@' है, जिससे असली वेबसाइट छिप सकती है",
    "uses look-alike (punycode) characters in the domain": "डोमेन में मिलते-जुलते अक्षर (punycode) हैं",
    "many hyphens in the domain name": "नाम में बहुत सारे हाइफ़न (-) हैं",
    "long chain of subdomains": "सबडोमेन की लंबी कतार है",
    "domain name contains words like kyc / verify / secure / bank": "नाम में kyc / verify / secure / bank जैसे शब्द हैं",
    "many digits in the domain name": "नाम में बहुत सारे अंक हैं",
    "link shortener: the real destination is hidden": "छोटा किया हुआ लिंक: असली वेबसाइट छिपी है",
    "The message was longer than 1000 characters, so only the first 1000 were checked.": "संदेश 1000 अक्षरों से लंबा था, इसलिए सिर्फ पहले 1000 अक्षर जांचे गए।",
    "Hidden or look-alike characters were cleaned before scoring.": "जांच से पहले छिपे हुए या मिलते-जुलते अक्षर साफ किए गए।",
    "Only a link was given, so only the link check was used. That is the weaker part of ScamShield.": "सिर्फ लिंक दिया गया, इसलिए केवल लिंक की जांच हुई। यह ScamShield का कमजोर हिस्सा है।",
    "The model flagged this but no specific warning sign was found. It may be a false alarm; genuine bank and OTP messages were the most common false alarms in my tests.": "जांच को यह संदिग्ध लगा, पर कोई खास संकेत नहीं मिला। यह गलत अलार्म भी हो सकता है; मेरे परीक्षणों में असली बैंक और OTP संदेश सबसे ज्यादा गलत अलार्म बने।",
    "I could not find readable text. Please paste the message as text.": "पढ़ने लायक लिखा हुआ संदेश नहीं मिला। कृपया संदेश टेक्स्ट के रूप में पेस्ट करें।",
}
HI_TIP = {
    "KYC / account-block scam": "बैंक कभी भी एसएमएस के लिंक से केवाईसी, पैन, कार्ड की जानकारी या OTP नहीं मांगते। क्लिक न करें। अपने बैंक का आधिकारिक ऐप खोलें या शाखा में जाएं।",
    "Electricity / utility cut-off scam": "बिजली विभाग मोबाइल नंबर पर एसएमएस भेजकर उसी दिन कनेक्शन काटने की धमकी नहीं देता। अपना बिल आधिकारिक वेबसाइट या ऐप पर देखें और संदेश में दिया नंबर अनदेखा करें।",
    "Lottery / prize scam": "जिस प्रतियोगिता में आपने हिस्सा ही नहीं लिया, उसे आप जीत नहीं सकते। इनाम पाने के लिए कभी 'फीस' या 'टैक्स' न दें।",
    "Fake job / task scam": "असली कंपनियां रजिस्ट्रेशन या जमा राशि नहीं मांगतीं। पैसे वाले टास्क के लिए अनजान टेलीग्राम या व्हाट्सएप ग्रुप से न जुड़ें।",
    "Refund / cashback scam": "रिफंड के लिए OTP, पिन या कार्ड की जानकारी की जरूरत नहीं होती। ऑर्डर आधिकारिक ऐप में देखें।",
    "UPI collect / wrong-payment scam": "पैसे पाने के लिए पिन की जरूरत नहीं होती। अनजान कलेक्ट रिक्वेस्ट को मना करें। अगर गलती से पैसे आ गए हैं, तो खुद वापस भेजने के बजाय अपने बैंक को बताएं।",
    "Parcel / customs-fee scam": "कूरियर की आधिकारिक वेबसाइट या ऐप पर ट्रैकिंग देखें। संदेश के लिंक से छोटी-मोटी 'फीस' न भरें।",
    "Instant-loan scam": "लोन के लिए पहले फीस न दें, और ऐसे लोन ऐप इंस्टॉल न करें जो कॉन्टैक्ट या फोटो की अनुमति मांगें।",
    "SIM / telecom disconnection scam": "टेलीकॉम कंपनियां एसएमएस 'वेरिफिकेशन' के नाम पर नंबर बंद नहीं करतीं। आधार या OTP साझा न करें। अपने ऑपरेटर के आधिकारिक ऐप में जांचें।",
    "Impersonation (police, officials, relatives)": "पुलिस और एजेंसियां फोन या एसएमएस पर पैसे लेकर मामले नहीं निपटातीं। कॉल काटें और खुद ढूंढे हुए नंबर से सच्चाई जांचें।",
    "Investment / guaranteed-returns scam": "कोई भी असली निवेश पक्के मुनाफे की गारंटी नहीं देता। किसी भी सलाहकार को सेबी की वेबसाइट पर जांचें।",
    "Account-takeover / login scam": "संदेश के लिंक से लॉगिन न करें। आधिकारिक ऐप खोलें या वेबसाइट का पता खुद टाइप करें।",
}
HI_DEFAULT_TIP = ("संदेश में दिए लिंक पर क्लिक न करें और दिए गए नंबर पर कॉल न करें। कंपनी के आधिकारिक ऐप या अपने "
                  "कार्ड/बिल पर छपे नंबर से संपर्क करें।")
HI_REPORT = ("अगर पैसे चले गए हैं या कोई कोड बता दिया है, तो तुरंत 1930 (राष्ट्रीय साइबर क्राइम हेल्पलाइन) पर कॉल करें "
             "और cybercrime.gov.in पर शिकायत करें।")


def _gauge(risk, thr, t):
    lo, hi = max(thr - 0.15, 0.0), min(thr + 0.15, 1.0)
    w_low, w_mid, w_high = lo * 100, (hi - lo) * 100, (1 - hi) * 100
    pos = min(max(risk, 0.0), 1.0) * 100
    z = t["zones"]
    return (
        "<div class='ss-gauge'><div class='ss-track'>"
        f"<div class='z-low' style='width:{w_low:.1f}%'></div>"
        f"<div class='z-unsure' style='width:{w_mid:.1f}%'></div>"
        f"<div class='z-high' style='width:{w_high:.1f}%'></div>"
        f"<div class='ss-ptr' style='left:{pos:.1f}%'></div></div>"
        "<div class='ss-scale'>"
        f"<span style='width:{w_low:.1f}%'>{z[0]}</span><span style='width:{w_mid:.1f}%'>{z[1]}</span>"
        f"<span style='width:{w_high:.1f}%'>{z[2]}</span></div>"
        f"<div class='ss-score'>{t['meter'].format(n=round(risk * 100), t=thr)}</div></div>")


def empty_html(hi=False):
    return f"<div class='ss-empty'>{UI['hi' if hi else 'en']['empty']}</div>"


def render(res, hi=False):
    t = UI["hi" if hi else "en"]
    tr = (lambda s: HI.get(s, s)) if hi else (lambda s: s)
    if not res["ok"]:
        return f"<div class='ss-empty'><b>{t['cant']}</b><br>{html.escape(tr(res['error']))}</div>"
    band = res["band"]
    out = [f"<div class='ss-result ss-{band}' role='region' aria-label='Result'>"]

    spans = []
    for i, w in enumerate(res["clean_text"].split()):
        s = res["trigger_strength"].get(i)
        spans.append(html.escape(w) if s is None else
                     f"<mark class='ss-mark' style='--a:{0.18 + 0.4 * s:.2f}'>{html.escape(w)}</mark>")
    legend = f"<div class='ss-legend'>{t['legend']}</div>" if res["trigger_strength"] and not res["only_url"] else ""
    out.append(f"<div class='ss-stage'><div class='ss-stamp'>{t['stamp'][band]}</div>"
               f"<div class='ss-bubble'>{' '.join(spans)}</div>{legend}</div>")

    out.append(f"<div class='ss-verdict'><h2>{t['title'][band]}</h2><p>{t['sub'][band]}</p></div>")
    out.append(_gauge(res["risk"], res["thr"], t))

    if res["category"]:
        cat = tr(res["category"])
        tip = HI_TIP.get(res["category"], HI_DEFAULT_TIP) if hi else res["tip"]
    else:
        cat, tip = None, (HI_DEFAULT_TIP if hi else res["tip"])
    report = HI_REPORT if hi else res["report_tip"]
    body = ""
    if cat:
        body += f"<p><b>{t['looks']}: {html.escape(cat)}</b></p>"
    if band != "low":
        body += "<ul class='ss-steps' style='margin-top:6px !important'>" + "".join(
            f"<li>{html.escape(s)}</li>" for s in t["steps"]) + "</ul>"
    body += f"<p>{html.escape(tip)}</p><p class='ss-muted' style='margin-top:6px'>{html.escape(report)}</p>"
    if band != "low":
        link = "https://wa.me/?text=" + quote(t["share_msg"])
        body += f"<a class='ss-share' href='{link}' target='_blank' rel='noopener noreferrer'>{t['share']}</a>"
    out.append(f"<div class='ss-sec'><h3>{t['what']}</h3>{body}</div>")

    if res["flags"]:
        li = "".join(f"<li>{html.escape(tr(f))}</li>" for f in res["flags"])
        out.append(f"<div class='ss-sec'><h3>{t['flags']}</h3><ul>{li}</ul></div>")

    if res["urls"]:
        rows = []
        for u in res["urls"]:
            if u["allowlisted"]:
                why = t["allow"]
            elif u["reasons"]:
                why = "; ".join(html.escape(tr(r)) for r in u["reasons"]) + ("।" if hi else ".")
            else:
                why = t["nosign"]
            rows.append(f"<div class='ss-link'><b>{html.escape(u['host'])}</b><br><span class='ss-muted'>"
                        f"{t['link_risk'].format(n=round(u['risk'] * 100))} {why}</span></div>")
        out.append(f"<div class='ss-sec'><h3>{t['links']}</h3>" + "".join(rows) + "</div>")

    if res["notes"]:
        out.append(f"<div class='ss-sec'><h3>{t['notes']}</h3><ul>"
                   + "".join(f"<li>{html.escape(tr(n))}</li>" for n in res["notes"]) + "</ul></div>")

    out.append(f"<div class='ss-foot'>{t['foot']}</div></div>")
    return "".join(out)


def run(text, thr, lang):
    hi = str(lang).startswith("ह")
    if not text or not str(text).strip():
        return empty_html(hi)
    return render(analyze(text, thr), hi)


MODEL_CARD = """
## What ScamShield is
A research demo that gives a quick second opinion on SMS, WhatsApp text and links. It is **not** a security product
and must not be your only check.

## How it works
1. Text is cleaned (look-alike letters, hidden characters, spaced-out letters).
2. A character n-gram logistic-regression model scores the message. It was trained on the UCI SMS Spam Collection
   (duplicates removed) plus 120 India-style messages I wrote.
3. Links are scored by a hostname-only gradient-boosting model, with a popular-domain list (Tranco top 10,000). Link
   shorteners and free hosting sites are never treated as trusted.
4. The score is explained by removing each word and seeing how much the score falls. Plain-language warning signs and a
   scam type are shown next to it.

## What it cannot do
- Read images, screenshots, QR codes, voice calls or attachments.
- Handle languages other than English, Hindi (Devanagari) and Hinglish.
- Recognise brand-new scam styles it has never seen. It learned from a small set of examples.
- Verify whether a bank, company or phone number is real.
- Give a probability. The score ranks messages; it is not calibrated.

## When it is likely to be wrong
- **Genuine bank alerts, OTPs and delivery messages can be flagged.** On my India test set about 1 in 8 genuine
  messages was a false alarm. These messages are full of amounts and numbers, which the first model learned to treat as
  spam.
- **Scams without a link or phone number are missed more often.** Removing links and phone numbers from my test scams
  dropped recall from 98% to 80%.
- **Real scammers write differently from my test messages.** Both my training and test messages were written by me
  with AI drafting help in a similar style, so the reported accuracy is probably too high for real-world messages.
- **Very short messages** and messages that mix scripts or contain unusual slang.
- **The link check is weak.** At 95% scam recall it would block most genuine sites. Scam pages on popular hosting
  sites are not caught by the domain check, and a brand-new genuine site looks suspicious.
- **Attacks I did not test.** I tried look-alike letters, spaced letters, hidden characters and digit swaps on a short
  list of keywords, and removing links. A determined attacker has many other options.
- **The Hindi text is a translation of fixed phrases.** The scam check itself works on your original message.

## Data and fairness notes
- UCI SMS data is old and mostly British, which is why it does not transfer to Indian messages.
- PhiUSIIL phishing URLs differ from real sites in ways unrelated to phishing; I only use URL-text features and test on
  held-out domains.
- No language model is used, so there is no prompt-injection risk from hidden instructions in a message.

## Privacy
This app does not store the messages you paste. The host's own server logs are outside my control, so do not paste
real personal details, OTPs or account numbers. The "Warn family on WhatsApp" button sends only a fixed warning text,
not your message.

## If you think you have been scammed
Call **1930** (national cyber-crime helpline) and report at **cybercrime.gov.in**. Tell your bank straight away.
"""

EXAMPLES = [
    ("Bank KYC warning", "Dear customer, your SBI account will be blocked today. Update KYC at http://sbi-kyc-update.example.com"),
    ("Real bank alert", "Rs 1,250.00 debited from A/c XX4821 on 12-Dec-26. Avl bal Rs 15,420.55. Not you? Call 1800-XXX-XXXX."),
    ("Bijli bill threat (Hinglish)", "Aapka bijli bill pending hai. Aaj raat connection kat jayega. Turant 98XXXXXXXX par call karein."),
    ("Real OTP message", "Your OTP is 483920. Do not share it with anyone."),
    ("Just a link", "http://paytm-refund-claim.in/offer?id=88231"),
    ("Tricky letters", "Your \u041aYC is p\u0435nding. Click http://bit.ly/3xYz12 to avoid block"),
]


def make_setter(text):
    return lambda: text


blocks_kwargs = {"title": "ScamShield: is this message a scam?"}
launch_kwargs = {}
_launch_params = inspect.signature(gr.Blocks.launch).parameters
for _name, _val in (("theme", THEME), ("css", CSS)):
    (launch_kwargs if _name in _launch_params else blocks_kwargs)[_name] = _val

SHIELD = ("<svg width='60' height='68' viewBox='0 0 64 72' aria-hidden='true'><path d='M32 3 6 13v20c0 18 11 30 26 36 "
          "15-6 26-18 26-36V13z' fill='#F4A71D'/><path d='M20 36l8 8 17-18' stroke='#1C1B4B' stroke-width='6' "
          "fill='none' stroke-linecap='round' stroke-linejoin='round'/></svg>")

with gr.Blocks(**blocks_kwargs) as demo:
    with gr.Row(elem_classes="ss-topbar"):
        gr.HTML(BRAND_HTML, elem_classes="ss-brand-wrap")
        theme_btn = gr.Button("Switch between light and dark mode", elem_classes="ss-theme", scale=0, min_width=52)
    gr.HTML(f"<div class='ss-hero'>{SHIELD}<div><h1>Got a message you're not sure about?</h1>"
            "<p>Paste it below. ScamShield tells you if it looks like a scam and what to do next.</p>"
            "<p class='ss-trust'>Free to use. No sign-up. This app does not save your messages.</p></div></div>")
    with gr.Tab("Check a message"):
        with gr.Row(equal_height=False):
            with gr.Column(scale=5, min_width=300, elem_classes="ss-panel"):
                gr.HTML("<div class='ss-h'>Paste your message</div>")
                box = gr.Textbox(lines=7, show_label=False,
                                 placeholder="Paste the SMS, WhatsApp text or link here. Hindi and Hinglish work too.")
                with gr.Row():
                    btn = gr.Button("Check this message", variant="primary", elem_classes="ss-go", scale=3)
                    clear = gr.Button("Clear", elem_classes="ss-clear", scale=1, min_width=90)
                gr.HTML("<p class='ss-hint'>No message handy? Try one of these:</p>")
                with gr.Row(elem_classes="ss-chips"):
                    chips = [(gr.Button(label, size="sm", elem_classes="ss-chip"), text) for label, text in EXAMPLES]
                lang = gr.Radio(["English", "हिन्दी"], value="English", label="Show the result in")
                with gr.Accordion("Advanced: how strict should the check be?", open=False):
                    thr = gr.Slider(0.2, 0.9, value=0.5, step=0.05, label="Alert threshold",
                                    info="Lower catches more scams but gives more false alarms.")
            with gr.Column(scale=6, min_width=300):
                out = gr.HTML(empty_html(False))
        btn.click(run, [box, thr, lang], out)
        thr.release(run, [box, thr, lang], out)
        lang.change(run, [box, thr, lang], out)
        clear.click(lambda l: ("", empty_html(str(l).startswith("ह"))), lang, [box, out])
        for chip, text in chips:
            chip.click(make_setter(text), None, box).then(run, [box, thr, lang], out)
    with gr.Tab("How well it works"):
        gr.HTML(results_html())
        with gr.Accordion("Show the exact numbers as tables", open=False):
            gr.Markdown(tables_markdown(), elem_classes="ss-doc")
    with gr.Tab("Limitations / Model card"):
        gr.HTML(story_html())
        with gr.Accordion("Read the full model card (text)", open=False):
            gr.Markdown(MODEL_CARD, elem_classes="ss-doc")
    gr.HTML("<p class='ss-muted' style='margin:12px 2px'>Research demo built for the Nexora AI Lab screening. "
            "Not a security product.</p>")

    theme_btn.click(fn=None, inputs=None, outputs=None, js=JS_TOGGLE)
    demo.load(fn=None, inputs=None, outputs=None, js=JS_RESTORE_V5)

if __name__ == "__main__":
    demo.launch(**launch_kwargs)