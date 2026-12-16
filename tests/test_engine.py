import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from normalize import normalize  # noqa: E402
from scamshield import analyze, extract_urls, reg_domain  # noqa: E402


def test_normalize_spacing_and_lookalikes():
    assert normalize("K Y C expires") == "KYC expires"
    assert normalize("p\u0430ytm") == "paytm"


def test_empty_and_symbol_only_input_is_handled():
    assert analyze("")["ok"] is False
    assert analyze("   ")["ok"] is False
    assert analyze("\U0001F600\U0001F600")["ok"] is False


def test_very_long_input_does_not_crash():
    assert analyze("hello " * 5000)["ok"] is True


def test_extract_urls_ignores_amounts_and_sentences():
    hosts = [h for _, h in extract_urls("Pay at bit.ly/3xYz12 now. Rs 2,300.00 debited from A/c XX4821.")]
    assert hosts == ["bit.ly"]


def test_registered_domain():
    assert reg_domain("www.sbi.co.in") == "sbi.co.in"
    assert reg_domain("accounts.google.com") == "google.com"


def test_shortener_is_never_trusted():
    res = analyze("http://bit.ly/abc")
    assert res["urls"][0]["risk"] >= 0.6


def test_scam_scores_above_genuine_otp():
    scam = analyze("Dear customer, your SBI account will be blocked today. Update KYC at http://sbi-kyc-update.example.com now.")
    otp = analyze("Your OTP is 483920. Do not share it with anyone.")
    assert scam["risk"] > otp["risk"]