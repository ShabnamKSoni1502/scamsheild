"""ScamShield engine: clean text -> score (SMS model + URL model) -> explain -> categorise -> advise.

Try it from the project root:
    python src/scamshield.py "Dear customer, your KYC expires today. Update at http://sbi-kyc.example.com"
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from normalize import normalize  # noqa: E402
from url_features import host_features  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MAX_CHARS = 1000

_VECS, _SMS = joblib.load(ROOT / "models" / "sms_model_v2.joblib")
_URL, _URL_COLS = joblib.load(ROOT / "models" / "url_model_v3_host_only.joblib")

_allow_file = ROOT / "assets" / "tranco_top10k.txt"
ALLOW = set(_allow_file.read_text(encoding="utf-8").split()) if _allow_file.exists() else set()

# Link shorteners hide the destination; shared/free hosts let anyone publish under a "good" domain.
# Neither may be treated as trustworthy just because the parent domain is popular.
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "rb.gy", "cutt.ly", "is.gd", "ow.ly",
              "shorturl.at", "tiny.cc", "rebrand.ly", "t.ly"}
SHARED_HOSTS = tuple(SHORTENERS) + (
    "t.me", "wa.me", "forms.gle", "docs.google.com", "sites.google.com", "blogspot.com", "weebly.com",
    "wixsite.com", "github.io", "firebaseapp.com", "web.app", "netlify.app", "vercel.app", "pages.dev",
    "herokuapp.com", "000webhostapp.com")
TLDS = {"com", "in", "net", "org", "co", "io", "me", "info", "xyz", "top", "online", "site", "app",
        "link", "ly", "gl", "to", "cc", "gov", "edu", "biz", "club", "shop", "live", "vip", "icu", "cfd"}
SLD = {"co", "com", "org", "net", "gov", "ac", "nic", "edu", "res"}

URL_RE = re.compile(
    r"(?:https?://|www\.)[^\s<>\"']+|\b(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/[^\s<>\"']*)?", re.I)


def reg_domain(host: str) -> str:
    p = host.split(".")
    if len(p) >= 3 and p[-2] in SLD and len(p[-1]) == 2:
        return ".".join(p[-3:])
    return ".".join(p[-2:])


def is_shared(host: str) -> bool:
    return any(host == d or host.endswith("." + d) for d in SHARED_HOSTS)


def extract_urls(text: str):
    found, seen = [], set()
    for m in URL_RE.finditer(text):
        raw = m.group(0).rstrip(".,;:!?)]}\"'")
        explicit = raw.lower().startswith(("http://", "https://", "www."))
        try:
            host = (urlparse(raw if "://" in raw else "http://" + raw).hostname or "").lower()
        except ValueError:
            continue
        if not host or "." not in host:
            continue
        if not explicit and host.split(".")[-1] not in TLDS:
            continue
        if raw not in seen:
            seen.add(raw)
            found.append((raw, host))
    return found


def analyse_url(raw: str, host: str) -> dict:
    f = host_features(raw)
    p = float(_URL.predict_proba(pd.DataFrame([f])[_URL_COLS])[0, 1])
    reg = reg_domain(host)
    shortener = host in SHORTENERS
    allow = (reg in ALLOW) and not is_shared(host)
    reasons = []
    if not allow:
        if f["is_ip_host"]:
            reasons.append("the address is a raw IP number, not a name")
        if f["has_at"]:
            reasons.append("contains '@', which can hide the real destination")
        if f["has_punycode"]:
            reasons.append("uses look-alike (punycode) characters in the domain")
        if f["n_hyphens_host"] >= 2:
            reasons.append("many hyphens in the domain name")
        if f["n_subdomains"] >= 3:
            reasons.append("long chain of subdomains")
        if f["n_keywords_host"] > 0:
            reasons.append("domain name contains words like kyc / verify / secure / bank")
        if f["n_digits_host"] >= 4:
            reasons.append("many digits in the domain name")
    if shortener:
        reasons.append("link shortener: the real destination is hidden")
    risk = 0.05 if allow else p
    if shortener:
        risk = max(risk, 0.6)
    return {"url": raw, "host": host, "registered_domain": reg, "model_p": round(p, 3),
            "risk": round(float(risk), 3), "allowlisted": allow, "shortener": shortener,
            "reasons": reasons}


# ---------- SMS scoring and explanation ----------
def sms_prob(texts):
    return _SMS.predict_proba(_VECS[0].transform(list(texts)))[:, 1]


def explain(text: str, top: int = 5) -> dict:
    """Word-occlusion: drop each word in turn and see how much the score falls."""
    toks = text.split()[:150]
    if not toks:
        return {}
    base = float(sms_prob([" ".join(toks)])[0])
    variants = [" ".join(toks[:i] + toks[i + 1:]) for i in range(len(toks))]
    drops = base - sms_prob(variants)
    order = np.argsort(-drops)[:top]
    top_drop = max(float(drops[order[0]]), 1e-9)
    return {int(i): float(drops[i] / top_drop) for i in order if drops[i] > 0.01}


# ---------- Red flags (simple, readable rules shown next to the model score) ----------
def _has(t, *pats):
    return all(re.search(p, t, re.I) for p in pats)


def _asks_secret(t):
    pat = re.compile(
        r"(share|send|give|tell|provide|enter|bhej\w*|bata\w*|daal\w*|भेज\w*|बता\w*|डाल\w*)"
        r".{0,40}?(otp|pin|cvv|password|card number|कार्ड नंबर|पिन)"
        r"|(otp|pin|cvv|ओटीपी).{0,30}?(share|send|bhej\w*|bata\w*)", re.I)
    neg = re.compile(r"\b(not|never|don'?t|na|mat|nahi|kabhi)\b|न करें|न करे|मत|कभी नहीं", re.I)
    legit_ctx = re.compile(r"delivery|driver|agent|partner|executive", re.I)
    for m in pat.finditer(t):
        window = t[max(0, m.start() - 25): m.end() + 25]
        if neg.search(window) or legit_ctx.search(window):
            continue
        return True
    return False


FLAGS = [
    ("Asks you to hand over a secret code or card detail (OTP, PIN, CVV)", _asks_secret),
    ("Asks you to pay a fee, tax or deposit to receive money or a prize", lambda t: _has(
        t, r"(pay|deposit|send|bhej\w*|jama|भरें|जमा).{0,30}(fees?|tax|gst|charges?|duty|शुल्क)|"
           r"(fees?|tax|gst|charges)\b.{0,30}(to (claim|receive|release|confirm|activate)|lene ke liye|पाने)")),
    ("Threatens to block, cut off or arrest you unless you act fast", lambda t: _has(
        t, r"(block|band ho|suspend|disconnect|deactivat|freez|\bcut\b|kat jayega|arrest|cancel|expire|बंद|काट|ब्लॉक)",
        r"(today|tonight|aaj|आज|within \d+|in \d+ ?(hour|hr|min)|24 ?(hour|hr)|immediately|turant|तुरंत|"
        r"urgent|last chance|\bnow\b|abhi|अभी)")),
    ("Asks you to call or WhatsApp a mobile number", lambda t: _has(
        t, r"(call|contact|whatsapp|msg|message|sampark|संपर्क|कॉल|बात करें).{0,30}\+?\d[\dXx]{8,}")),
    ("Promises a prize, bonus or guaranteed returns you never asked for", lambda t: _has(
        t, r"(you (have )?won|lucky draw|lottery|jackpot|jeet|inaam|inam|इनाम|लॉटरी|guaranteed|"
           r"bonus of rs|gift voucher|free (trip|recharge|iphone))")),
    ("Asks you to install an app or scan a QR code", lambda t: _has(
        t, r"(install|download).{0,25}(app|apk)|scan (this |the )?qr|qr code")),
    ("Claims to be police, a court or a government officer", lambda t: _has(
        t, r"(cyber ?crime|police|customs officer|arrest|court|साइबर क्राइम|पुलिस)")),
]

# ---------- Scam categories and safe-action tips ----------
CATS = {
    "KYC / account-block scam": ([r"\bkyc\b", r"केवाईसी", r"\bpan\b", r"aadhaar|aadhar|आधार",
                                  r"(account|khata|खाता|card|atm).{0,40}(block|band|freez|suspend|restrict|बंद|ब्लॉक)"],
                                 "Banks never ask for KYC, PAN, card details or OTP through SMS links. Don't click. "
                                 "Open your bank's official app or visit the branch."),
    "Electricity / utility cut-off scam": ([r"bijli|बिजली|electricity|power (supply|connection)|meter",
                                            r"disconnect|\bcut\b|kat |काट|कटेगा"],
                                           "Electricity boards don't threaten same-day disconnection by SMS to a mobile "
                                           "number. Check your bill on the official site or app and ignore the number given."),
    "Lottery / prize scam": ([r"lottery|lucky draw|लॉटरी|inaam|inam|इनाम|prize|you (have )?won|jeet|winner|"
                              r"gift voucher|free (trip|holiday|recharge)", r"claim|congratulations|बधाई"],
                             "You can't win a contest you never entered. Never pay a 'fee' or 'tax' to receive a prize."),
    "Fake job / task scam": ([r"\bjob\b|naukri|hiring|work from home|ghar (baithe|se)|घर बैठे|earn|kamaye|कमाएं|"
                              r"salary|per task|data entry", r"fee|deposit|registration|telegram|whatsapp|जुड़ें|रजिस्ट्रेशन"],
                             "Real employers don't charge registration or deposit fees. Don't join unknown Telegram or "
                             "WhatsApp groups for paid tasks."),
    "Refund / cashback scam": ([r"refund|cashback|रिफंड|paisa wapas",
                                r"otp|card|bank|net ?banking|verify|link|bank detail"],
                               "Refunds never need your OTP, PIN or card details. Check the order in the official app."),
    "UPI collect / wrong-payment scam": ([r"\bupi\b|collect request|payment request|यूपीआई|\bqr\b",
                                          r"\bpin\b|approve|accept|scan|पिन|स्वीकार|by mistake|galti"],
                                         "You never need a PIN to receive money. Decline unknown collect requests. If money "
                                         "arrived by mistake, report it to your bank instead of sending it back yourself."),
    "Parcel / customs-fee scam": ([r"parcel|courier|package|shipment|customs|पार्सल|कूरियर",
                                   r"fee|duty|pay|address|re-?deliver|held|atka|वापस|शुल्क"],
                                  "Check tracking on the courier's official site or app. Don't pay small 'fees' through "
                                  "links in messages."),
    "Instant-loan scam": ([r"\bloan\b|लोन", r"no (cibil|document)|bina|instant|pre-?approved|processing fee|"
                                              r"insurance first|install|मंज़ूर|बिना"],
                          "Don't pay a fee to get a loan, and don't install loan apps that ask for contacts or photos."),
    "SIM / telecom disconnection scam": ([r"\bsim\b|mobile number|your number",
                                          r"disconnect|deactivat|band ho|block|verification|illegal"],
                                         "Telecom companies don't disconnect numbers over an SMS 'verification'. Don't share "
                                         "Aadhaar or OTP. Check with your operator's official app."),
    "Impersonation (police, officials, relatives)": ([r"cyber ?crime|police|customs officer|bank manager|arrest|accident|"
                                                      r"relative|साइबर|बैंक मैनेजर",
                                                      r"case|arrest|aadhaar|otp|urgent|settlement|immediately|turant|तुरंत"],
                                                     "Police and agencies don't settle cases through phone or SMS payments. "
                                                     "Hang up and verify using a number you look up yourself."),
    "Investment / guaranteed-returns scam": ([r"invest|crypto|share market|trading|guaranteed|double|returns",
                                              r"guarantee|%|days|membership|join"],
                                             "No genuine investment guarantees returns. Check any adviser on the SEBI website."),
    "Account-takeover / login scam": ([r"(email|whatsapp|account|login|व्हाट्सएप|social media).{0,40}"
                                       r"(ban|delete|hack|unusual|suspend|storage|बंद)",
                                       r"verify|log ?in|confirm|recover|link|सत्यापित"],
                                      "Don't log in through links in messages. Open the official app or type the address yourself."),
}
DEFAULT_TIP = ("Don't click links or call numbers in the message. Contact the company using its official app or the "
               "number printed on your card or bill.")
REPORT_TIP = "If you lost money or shared a code, call 1930 (national cyber-crime helpline) and report at cybercrime.gov.in."


def categorise(t: str):
    best, best_n = None, 0
    for name, (frags, _) in CATS.items():
        n = sum(bool(re.search(f, t, re.I)) for f in frags)
        if n > best_n:
            best, best_n = name, n
    return (best, CATS[best][1]) if best else (None, None)


def band_for(risk: float, thr: float) -> str:
    if risk >= thr + 0.15:
        return "high"
    if risk >= thr - 0.15:
        return "unsure"
    return "low"


def analyze(text, thr: float = 0.5) -> dict:
    if not isinstance(text, str) or not text.strip():
        return {"ok": False, "error": "Paste an SMS, WhatsApp message or link to check."}
    raw = text.strip()
    notes = []
    if len(raw) > MAX_CHARS:
        raw = raw[:MAX_CHARS]
        notes.append("The message was longer than 1000 characters, so only the first 1000 were checked.")
    clean = normalize(raw)
    if not any(ch.isalnum() for ch in clean):
        return {"ok": False, "error": "I could not find readable text. Please paste the message as text."}
    if clean != re.sub(r"\s+", " ", raw):
        notes.append("Hidden or look-alike characters were cleaned before scoring.")

    urls = [analyse_url(r, h) for r, h in extract_urls(raw)[:5]]
    remaining = URL_RE.sub("", raw).strip(" .,;:-\n")
    only_url = bool(urls) and len(remaining.split()) <= 2

    sms_p, trig = None, {}
    if not only_url:
        sms_p = float(sms_prob([clean])[0])
        trig = explain(clean)
    worst_url = max((u["risk"] for u in urls), default=None)

    if only_url:
        risk = worst_url
        notes.append("Only a link was given, so only the link check was used. That is the weaker part of ScamShield.")
    elif worst_url is not None:
        risk = max(sms_p, 0.75 * sms_p + 0.25 * worst_url)
    else:
        risk = sms_p
    risk = float(min(max(risk, 0.0), 1.0))
    band = band_for(risk, thr)

    flags = [name for name, fn in FLAGS if fn(clean)] if not only_url else []
    if any(not u["allowlisted"] and not u["shortener"] for u in urls) and not only_url:
        flags.append("Contains a link to a website that is not a well-known domain")
    if any(u["shortener"] for u in urls):
        flags.append("Uses a link shortener, which hides where the link really goes")

    category, tip = (None, None)
    if band != "low" and not only_url:
        category, tip = categorise(clean)
    if band != "low" and not flags and not urls:
        notes.append("The model flagged this but no specific warning sign was found. It may be a false alarm; "
                     "genuine bank and OTP messages were the most common false alarms in my tests.")

    return {"ok": True, "risk": round(risk, 3), "sms_p": None if sms_p is None else round(sms_p, 3),
            "thr": float(thr), "band": band, "clean_text": clean, "trigger_strength": trig,
            "urls": urls, "flags": flags, "category": category, "tip": tip or DEFAULT_TIP,
            "report_tip": REPORT_TIP, "notes": notes, "only_url": only_url}


if __name__ == "__main__":
    msg = " ".join(sys.argv[1:]) or "Dear customer, your KYC expires today. Update at http://sbi-kyc.example.com"
    print(json.dumps(analyze(msg), indent=2, ensure_ascii=False))