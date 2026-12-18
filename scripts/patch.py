"""Upgrade app/app.py (the v4 version) with the animated story tab, top bar and sun/moon toggle.
Run once from the project root:  python scripts/patch_v5.py
A backup is saved as app/app.py.bak. Running it twice is safe."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app" / "app.py"
text = APP.read_text(encoding="utf-8")

if "from story import" in text:
    print("app/app.py is already patched. Nothing to do.")
    raise SystemExit(0)

if "from charts import" not in text:
    raise SystemExit("app/app.py is not the v4 version (it does not import charts). "
                     "Install app_v4.py and charts.py first, then run this again.")
if not (ROOT / "app" / "story.py").exists():
    raise SystemExit("app/story.py is missing. Save story.py into the app folder first.")

EDITS = [
    ("from charts import CHART_CSS, results_html, tables_markdown  # noqa: E402",
     "from charts import CHART_CSS, results_html, tables_markdown  # noqa: E402\n"
     "from story import BRAND_HTML, JS_RESTORE_V5, STORY_CSS, story_html  # noqa: E402"),
    ('""" + CHART_CSS', '""" + CHART_CSS + STORY_CSS'),
    ('    with gr.Row(elem_classes="ss-themebar"):\n'
     '        theme_btn = gr.Button("Switch light / dark mode", size="sm", elem_classes="ss-theme")',
     '    with gr.Row(elem_classes="ss-topbar"):\n'
     '        gr.HTML(BRAND_HTML, elem_classes="ss-brand-wrap")\n'
     '        theme_btn = gr.Button("Switch between light and dark mode", elem_classes="ss-theme", scale=0, min_width=52)'),
    ('    with gr.Tab("Limitations / Model card"):\n'
     '        gr.Markdown(MODEL_CARD, elem_classes="ss-doc")',
     '    with gr.Tab("Limitations / Model card"):\n'
     '        gr.HTML(story_html())\n'
     '        with gr.Accordion("Read the full model card (text)", open=False):\n'
     '            gr.Markdown(MODEL_CARD, elem_classes="ss-doc")'),
    ("js=JS_RESTORE)", "js=JS_RESTORE_V5)"),
]

for i, (old, new) in enumerate(EDITS, 1):
    if text.count(old) != 1:
        raise SystemExit(f"Edit {i} could not be applied (found {text.count(old)} matches). "
                         "Your app.py differs from v4. Nothing was changed. Send me this message.")
    text = text.replace(old, new)

(ROOT / "app" / "app.py.bak").write_text(APP.read_text(encoding="utf-8"), encoding="utf-8")
APP.write_text(text, encoding="utf-8")
print("Patched app/app.py (backup saved as app/app.py.bak). Now run: python app/app.py")