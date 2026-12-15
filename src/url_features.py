"""URL-only features, computable from the URL string alone."""
import math
import re
from collections import Counter
from urllib.parse import urlparse

KEYWORDS = ["login", "verify", "secure", "account", "update", "bank", "kyc",
            "confirm", "password", "signin", "pay", "wallet", "free", "bonus"]


def entropy(s: str) -> float:
    if not s:
        return 0.0
    c = Counter(s)
    return -sum(v / len(s) * math.log2(v / len(s)) for v in c.values())


def url_features(url: str) -> dict:
    u = str(url).strip()
    p = urlparse(u if "://" in u else "http://" + u)
    host = (p.hostname or "").lower()
    path = p.path or ""
    labels = host.split(".") if host else []
    low = u.lower()
    return {
        "url_len": len(u),
        "host_len": len(host),
        "path_len": len(path),
        "n_dots": host.count("."),
        "n_subdomains": max(len(labels) - 2, 0),
        "n_hyphens_host": host.count("-"),
        "n_digits": sum(ch.isdigit() for ch in u),
        "digit_ratio": sum(ch.isdigit() for ch in u) / max(len(u), 1),
        "has_at": int("@" in u),
        "n_query_params": u.count("="),
        "n_percent": u.count("%"),
        "n_slashes": path.count("/"),
        "is_ip_host": int(bool(re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host))),
        "has_punycode": int("xn--" in host),
        "n_keywords": sum(k in low for k in KEYWORDS),
        "host_entropy": entropy(host),
        "tld_len": len(labels[-1]) if labels else 0,
        "is_https": int(p.scheme == "https"),
        "has_www": int(host.startswith("www.")),
    }
def host_features(url: str) -> dict:
    """Features from the hostname only (ignores path and query)."""
    u = str(url).strip()
    p = urlparse(u if "://" in u else "http://" + u)
    host = (p.hostname or "").lower()
    labels = host.split(".") if host else []
    n_dig = sum(ch.isdigit() for ch in host)
    return {
        "host_len": len(host),
        "n_dots": host.count("."),
        "n_subdomains": max(len(labels) - 2, 0),
        "n_hyphens_host": host.count("-"),
        "n_digits_host": n_dig,
        "host_digit_ratio": n_dig / max(len(host), 1),
        "is_ip_host": int(bool(re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host))),
        "has_punycode": int("xn--" in host),
        "has_at": int("@" in u),
        "n_keywords_host": sum(k in host for k in KEYWORDS),
        "host_entropy": entropy(host),
        "tld_len": len(labels[-1]) if labels else 0,
        "longest_label": max((len(x) for x in labels), default=0),
    }