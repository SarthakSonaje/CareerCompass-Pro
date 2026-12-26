"""Meridian visual design for CareerCompass.

All controls stay native Streamlit/Python widgets; this module supplies the
two coordinated palettes, photo asset, and theme-aware presentation helpers.
"""

PALETTES = {
    'Light': {
        'page':'#F2F9F8', 'sidebar':'#FFFFFF', 'panel':'#FFFFFF',
        'soft':'#E7F4F1', 'field':'#FFFFFF', 'metric':'#E9F5F3',
        'fg':'#15343D', 'muted':'#5D7478', 'border':'#D6E8E4',
        'control':'#B8D9D2', 'accent':'#087D75', 'hover':'#08655F',
        'highlight':'#087D75', 'focus':'#C7E9E2', 'shadow':'rgba(27,85,86,.07)',
        'hero':'#F0F9F7', 'glass':'rgba(255,255,255,.91)',
        'glass-border':'rgba(255,255,255,.93)', 'gold':'#996B40',
        'gold-soft':'#F7EBDD','chart2':'#CA976B',
        'brand-upper':'#073B49', 'brand-lower':'#00A98E',
        'button-primary':'linear-gradient(112deg,#086C63 0%,#087D75 100%)',
        'button-primary-hover':'linear-gradient(112deg,#087B70 0%,#096C65 100%)',
        'button-primary-border':'#087D75','button-primary-shadow':'rgba(5,111,99,.20)',
        'button-soft':'linear-gradient(110deg,#E2F6EE 0%,#F0FAF6 100%)',
        'button-soft-hover':'linear-gradient(110deg,#D2F0E5 0%,#E3F7EF 100%)',
        'button-soft-border':'#BFE5D8','button-soft-text':'#07564E',
        'button-tile':'#BCEBD9','button-tile-text':'#07564E',
        'button-arrow':'#B6EAD8','button-arrow-text':'#07564E',
        'hero-overlay':'linear-gradient(90deg,#F0F9F7 0%,#F0F9F7 31%,rgba(240,249,247,.95) 40%,rgba(240,249,247,.74) 47%,rgba(240,249,247,.12) 65%,transparent 82%)',
        'mobile-overlay':'linear-gradient(90deg,rgba(240,249,247,.97) 0%,rgba(240,249,247,.91) 70%,rgba(240,249,247,.75) 100%)',
    },
    'Dark': {
        'page':'#0D2630', 'sidebar':'#112D37', 'panel':'#17353F',
        'soft':'#204650', 'field':'#1A3943', 'metric':'#1C4049',
        'fg':'#F1F8F7', 'muted':'#B7CECF', 'border':'#35545D',
        'control':'#4A7279', 'accent':'#087C73', 'hover':'#096B64',
        'highlight':'#79E8D4', 'focus':'#315B60', 'shadow':'rgba(0,0,0,.15)',
        'hero':'#0D2630', 'glass':'rgba(22,51,60,.90)',
        'glass-border':'rgba(121,232,212,.27)', 'gold':'#F7D6A7',
        'gold-soft':'#514A3C','chart2':'#E2B67D',
        'brand-upper':'#D3F9ED', 'brand-lower':'#48E9C3',
        'button-primary':'linear-gradient(112deg,#08675E 0%,#087D75 100%)',
        'button-primary-hover':'linear-gradient(112deg,#087B70 0%,#096C65 100%)',
        'button-primary-border':'#329B8F','button-primary-shadow':'rgba(0,0,0,.22)',
        'button-soft':'linear-gradient(110deg,#20484F 0%,#1B5255 100%)',
        'button-soft-hover':'linear-gradient(110deg,#285B60 0%,#226360 100%)',
        'button-soft-border':'#397479','button-soft-text':'#E0FFF5',
        'button-tile':'#347876','button-tile-text':'#E0FFF5',
        'button-arrow':'#AAEFDA','button-arrow-text':'#0C554D',
        'hero-overlay':'linear-gradient(90deg,#0D2630 0%,#0D2630 31%,rgba(13,38,48,.97) 40%,rgba(13,38,48,.84) 47%,rgba(13,38,48,.29) 66%,rgba(13,38,48,.07) 100%)',
        'mobile-overlay':'linear-gradient(90deg,rgba(13,38,48,.97) 0%,rgba(13,38,48,.93) 68%,rgba(13,38,48,.78) 100%)',
    },
}

NAV_ICONS = {
    'Home': ':material/home:',
    'Explore careers': ':material/work_outline:',
    'My assessment': ':material/assignment:',
    'My results': ':material/leaderboard:',
    'My learning plan': ':material/route:',
    'Reports': ':material/description:',
    'Career guidance': ':material/school:',
}

FIELD_ICONS = {
    'Business': ':material/business_center:',
    'Creative': ':material/palette:',
    'Education': ':material/school:',
    'Engineering': ':material/engineering:',
    'Health': ':material/health_and_safety:',
    'Media': ':material/newspaper:',
    'Public service': ':material/volunteer_activism:',
    'Science': ':material/science:',
    'Technology': ':material/terminal:',
}

BRAND_HTML = '<div class="meridian-brand"><span class="meridian-brand-icon" aria-hidden="true"></span><span class="meridian-brand-wordmark">CareerCompass</span></div>'

HERO_PREVIEW = """
<div class="meridian-preview-stack">
    <div class="meridian-glass-card">
        <div class="meridian-glass-title"><span class="meridian-glass-icon" aria-hidden="true">✦</span><strong>Your strengths</strong></div>
        <p>Discover what you do well.</p>
        <div class="meridian-bars" aria-hidden="true"><i></i><i></i><i></i></div>
    </div>
    <div class="meridian-glass-card">
        <div class="meridian-glass-title"><span class="meridian-glass-icon warm" aria-hidden="true">▤</span><strong>Your learning path</strong></div>
        <p>Build skills at your own pace.</p>
        <div class="meridian-path" aria-hidden="true"><i></i><b></b><i></i><b></b><i></i></div>
    </div>
</div>
"""

def theme_css(theme, include_hero=False):
    palette = PALETTES.get(theme, PALETTES['Light'])
    variables = ';'.join(f'--cc-{key}:{value}' for key,value in palette.items())
    scheme = 'dark' if theme == 'Dark' else 'light'
    return '<style>:root,.stApp{{{vars};color-scheme:{scheme};--primary-color:var(--cc-accent);--background-color:var(--cc-page);--secondary-background-color:var(--cc-soft);--text-color:var(--cc-fg)}}\n{css}</style>'.format(vars=variables,scheme=scheme,css=CSS)

CSS = r"""
/* One theme system for the entire application; never inherit a dark field in light mode. */
html, body, .stApp, [data-testid="stAppViewContainer"] {
    background:var(--cc-page)!important;color:var(--cc-fg)!important;
    font-family:"Inter","Segoe UI",system-ui,-apple-system,sans-serif!important;
}
.stApp [data-testid="stMain"] {background:var(--cc-page)!important;}
.stApp .block-container {max-width:1440px;padding:4.05rem clamp(1rem,3vw,3.2rem) 3rem;}
.stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp label,
.stApp [data-testid="stMetricValue"],.stApp summary {color:var(--cc-fg)!important;}
.stApp h1{font-weight:760;letter-spacing:-.045em;font-size:clamp(2rem,3.15vw,2.9rem);line-height:1.16}
.stApp h2{font-weight:720;letter-spacing:-.025em}
.stApp h3{font-weight:700;letter-spacing:-.018em}
.stApp p,.stApp li,.stApp [data-testid="stMarkdownContainer"]{color:var(--cc-fg);}
.stApp [data-testid="stCaptionContainer"],.stApp [data-testid="stCaptionContainer"] *{color:var(--cc-muted)!important;opacity:1!important;}
.stApp a{color:var(--cc-highlight)!important;text-underline-offset:3px}
.stApp hr{border-color:var(--cc-border)!important;margin:1.45rem 0!important}

/* Persistent, collapsible sidebar and a compact theme control. */
[data-testid="stSidebar"],[data-testid="stSidebarContent"]{
    background:var(--cc-sidebar)!important;color:var(--cc-fg)!important;
}
[data-testid="stSidebar"]{border-right:1px solid var(--cc-border)!important;}
[data-testid="stSidebar"] [data-testid="stSidebarContent"]{padding-top:.6rem}
/* Signature concept 22: folded solid facets, diamond-shaped negative space. */
.meridian-brand {display:flex;align-items:center;gap:11px;margin:1rem 0 1.25rem;
    color:var(--cc-fg);white-space:nowrap;}
.meridian-brand-wordmark{font-family:"Inter","Segoe UI",system-ui,-apple-system,sans-serif;
    font-size:1.1rem;font-weight:700;letter-spacing:-.045em;line-height:1.2;}
.meridian-brand-icon{display:inline-block;flex:none;width:36px;height:34px;position:relative;}
.meridian-brand-icon::before,.meridian-brand-icon::after{content:"";position:absolute;inset:0;display:block;}
.meridian-brand-icon::before{background:var(--cc-brand-upper);clip-path:polygon(0 33%,42% 0,75% 0,100% 24%,75% 44%,53% 22%,26% 52%,0 70%);}
.meridian-brand-icon::after{background:var(--cc-brand-lower);clip-path:polygon(0 69%,26% 51%,53% 78%,75% 56%,100% 75%,75% 100%,41% 100%);}
 .stApp [data-testid="stSidebar"] .stButton button{
    min-height:47px!important;border:1px solid var(--cc-border)!important;border-radius:11px!important;
    text-align:left!important;background:var(--cc-soft)!important;color:var(--cc-fg)!important;
    padding:.45rem .65rem!important;box-shadow:none!important;justify-content:flex-start!important;
    transition:background .17s ease,border-color .17s ease,box-shadow .17s ease!important;
}
[data-testid="stSidebar"] .stButton button>div {justify-content:flex-start!important;text-align:left!important;}
[data-testid="stSidebar"] .stButton button[kind] p {color:inherit!important;font-weight:600!important;}
 .stApp [data-testid="stSidebar"] .stButton button[kind^="primary"]{
    color:#FFFFFF!important;background:var(--cc-button-primary)!important;border:1px solid var(--cc-button-primary-border)!important;
    box-shadow:0 3px 10px var(--cc-button-primary-shadow)!important;
}
 .stApp [data-testid="stSidebar"] .stButton button[kind^="secondary"]:hover{background:var(--cc-button-soft-hover)!important;color:var(--cc-button-soft-text)!important;border-color:var(--cc-highlight)!important;}
 .stApp [data-testid="stSidebar"] .stButton button[kind^="primary"]:hover{background:var(--cc-button-primary-hover)!important;color:#FFFFFF!important;}
[data-testid="stSidebar"] .stButton button :is(svg,span){color:inherit!important;}
.stApp [data-testid="stSidebar"] .stButton button [data-testid="stIconMaterial"]{display:inline-grid!important;place-items:center!important;width:28px!important;height:28px!important;flex:0 0 28px!important;background:var(--cc-button-tile)!important;color:var(--cc-button-tile-text)!important;border-radius:8px!important;font-size:18px!important;}
.stApp [data-testid="stSidebar"] .stButton button[kind^="primary"] [data-testid="stIconMaterial"]{background:rgba(255,255,255,.14)!important;color:#FFFFFF!important;}
[data-testid="stHeader"] {background:var(--cc-page)!important;color:var(--cc-fg)!important;z-index:100;}
[data-testid="stToolbarActions"],[data-testid="stDecoration"],#MainMenu,footer {visibility:hidden!important;}
[data-testid="stAppViewerBadge"],[data-testid="stAppViewerBadgeContainer"],[data-testid="stManageAppButton"],[class*="viewerBadge"],[class*="manageApp"],button[aria-label="Manage app"]{display:none!important;}
:is([data-testid="stSidebarCollapsedControl"],[data-testid="stSidebarCollapseButton"],[data-testid="collapsedControl"]){visibility:visible!important;opacity:1!important;color:var(--cc-fg)!important;}
:is([data-testid="stSidebarCollapsedControl"],[data-testid="stSidebarCollapseButton"],[data-testid="collapsedControl"]) button{
    background:var(--cc-button-soft)!important;color:var(--cc-button-soft-text)!important;border:1px solid var(--cc-button-soft-border)!important;border-radius:10px!important;}
:is([data-testid="stSidebarCollapsedControl"],[data-testid="stSidebarCollapseButton"],[data-testid="collapsedControl"]) *{color:var(--cc-fg)!important;opacity:1!important;}
.st-key-theme_dock {position:fixed!important;top:.52rem;right:1.15rem;z-index:1100;width:max-content!important;max-width:calc(100vw - 4.5rem);
    background:var(--cc-panel);padding:3px 5px;border:1px solid var(--cc-border);border-radius:999px;box-shadow:0 3px 14px var(--cc-shadow);}
.st-key-theme_dock [data-testid="stSegmentedControl"]{margin:0!important;}

/* Premium hybrid action buttons — design 1 (gradient) and design 2 (soft mint).
   Limit rules to native action widgets, never dropdowns or compact toggles. */
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button:is([kind^="primary"],[kind^="secondary"]) {
    min-height:52px!important;padding:.6rem .8rem!important;border-radius:13px!important;
    font-weight:680!important;gap:.65rem!important;line-height:1.25!important;
    transition:background .17s ease,border-color .17s ease,box-shadow .17s ease,transform .17s ease!important;
}
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button p {
    font-weight:680!important;font-size:.95rem!important;line-height:1.3!important;white-space:normal!important;
    overflow-wrap:anywhere!important;
}
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button[kind^="primary"]{
    color:#FFFFFF!important;background:var(--cc-button-primary)!important;
    border:1px solid var(--cc-button-primary-border)!important;
    box-shadow:0 5px 13px var(--cc-button-primary-shadow)!important;
}
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button[kind^="primary"] p{color:#FFFFFF!important;}
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button[kind^="primary"]:hover:not(:disabled){
    background:var(--cc-button-primary-hover)!important;box-shadow:0 7px 17px var(--cc-button-primary-shadow)!important;transform:translateY(-1px);
}
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button[kind^="secondary"]{
    background:var(--cc-button-soft)!important;color:var(--cc-button-soft-text)!important;
    border:1px solid var(--cc-button-soft-border)!important;box-shadow:0 3px 9px var(--cc-shadow)!important;
}
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button[kind^="secondary"] p{color:inherit!important;}
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button[kind^="secondary"]:hover:not(:disabled){
    background:var(--cc-button-soft-hover)!important;border-color:var(--cc-highlight)!important;
    box-shadow:0 5px 12px var(--cc-shadow)!important;transform:translateY(-1px);
}
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button:not(:disabled):active{transform:translateY(0);}
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button [data-testid="stIconMaterial"]{
    display:inline-grid!important;place-items:center!important;flex:0 0 auto!important;
    width:30px!important;height:30px!important;font-size:19px!important;border-radius:9px!important;
}
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button[kind^="primary"] [data-testid="stIconMaterial"]{
    background:rgba(255,255,255,.12)!important;color:#FFFFFF!important;
}
.stApp [data-testid="stMain"] :is(.stButton,.stDownloadButton,.stFormSubmitButton) button[kind^="secondary"] [data-testid="stIconMaterial"]{
    background:var(--cc-button-tile)!important;color:var(--cc-button-tile-text)!important;
}
/* Directional action buttons have a separate round arrow on the right.
   Keep utility actions such as download, retake and assessment choices arrow-free. */
.stApp [data-testid="stMain"] :is([class*="st-key-field_"],[class*="st-key-meridian_step_"],.st-key-meridian_start,
    [class*="st-key-directory_"],[class*="st-key-result_"],[class*="st-key-development_"],[class*="st-key-cta_"]) .stButton button{
    justify-content:flex-start!important;text-align:left!important;
}
.stApp [data-testid="stMain"] :is([class*="st-key-field_"],[class*="st-key-meridian_step_"],.st-key-meridian_start,
    [class*="st-key-directory_"],[class*="st-key-result_"],[class*="st-key-development_"],[class*="st-key-cta_"]) .stButton button > div{
    flex:1 1 auto!important;min-width:0!important;justify-content:flex-start!important;text-align:left!important;
}
.stApp [data-testid="stMain"] :is([class*="st-key-field_"],[class*="st-key-meridian_step_"],.st-key-meridian_start,
    [class*="st-key-directory_"],[class*="st-key-result_"],[class*="st-key-development_"],[class*="st-key-cta_"]) .stButton button::after{
    content:"→";display:inline-grid!important;place-items:center!important;margin-inline-start:auto!important;
    width:30px;height:30px;flex:0 0 30px;border-radius:50%;font-family:Arial,sans-serif;
    background:var(--cc-button-arrow);color:var(--cc-button-arrow-text);font-size:20px;font-weight:700;
    transition:transform .17s ease;
}
.stApp [data-testid="stMain"] :is([class*="st-key-field_"],[class*="st-key-meridian_step_"],.st-key-meridian_start,
    [class*="st-key-directory_"],[class*="st-key-result_"],[class*="st-key-development_"],[class*="st-key-cta_"]) .stButton button[kind^="primary"]::after{
    color:#FFFFFF;background:rgba(255,255,255,.14);
}
.stApp [data-testid="stMain"] :is([class*="st-key-field_"],[class*="st-key-meridian_step_"],.st-key-meridian_start,
    [class*="st-key-directory_"],[class*="st-key-result_"],[class*="st-key-development_"],[class*="st-key-cta_"]) .stButton button:hover:not(:disabled)::after{
    transform:translateX(2px);
}
.stApp button:focus-visible{outline:2px solid var(--cc-highlight)!important;outline-offset:2px!important;}
.stApp button:disabled{opacity:.55!important;cursor:not-allowed!important;box-shadow:none!important;}
/* Adaptive skill check: generous, left-aligned choices work for longer scenarios. */
.stApp .st-key-assessment_options .stButton button{min-height:48px!important;padding:.7rem 1rem!important;justify-content:flex-start!important;text-align:left!important;}
.stApp .st-key-assessment_options .stButton button>div{width:100%!important;justify-content:flex-start!important;text-align:left!important;}
.stApp .st-key-assessment_options .stButton button p{font-size:1rem!important;text-align:left!important;line-height:1.45!important;white-space:normal!important;}
.stApp [data-testid="stSidebar"] .stButton button[kind^="primary"] :is(p,[data-testid="stMarkdownContainer"]){color:#FFFFFF!important;}
.stApp [data-testid="stSidebar"] .stButton button[kind^="secondary"] :is(p,[data-testid="stMarkdownContainer"]){color:var(--cc-fg)!important;}
.stApp :is([data-testid="stSidebar"],[data-testid="stMain"]) :is(.stButton,.stDownloadButton,.stFormSubmitButton) button span[data-has-shortcut]{gap:7px!important;min-width:0!important;}
.stApp :is([data-testid="stSidebar"],[data-testid="stMain"]) :is(.stButton,.stDownloadButton,.stFormSubmitButton) button .stMarkdownEllipsis{white-space:normal!important;overflow-wrap:anywhere!important;}
.stApp :is([data-testid="stSegmentedControl"],[data-testid="stButtonGroup"],[data-baseweb="button-group"]) button,
.stApp button[kind^="segmented"],.stApp button[kind^="pills"]{
    background:var(--cc-button-soft)!important;border-color:var(--cc-button-soft-border)!important;color:var(--cc-button-soft-text)!important;box-shadow:none!important;
    min-height:37px!important;font-weight:650!important;transition:background .17s ease,border-color .17s ease!important;}
.stApp :is([data-testid="stSegmentedControl"],[data-testid="stButtonGroup"],[data-baseweb="button-group"]) button:is([aria-pressed="true"],[aria-checked="true"],[data-selected="true"]),
.stApp button[kind="segmented_controlActive"],.stApp button[kind="pillsActive"]{
    background:var(--cc-button-primary)!important;border-color:var(--cc-button-primary-border)!important;color:#FFFFFF!important;}
.stApp :is([data-testid="stSegmentedControl"],[data-testid="stButtonGroup"]) button:hover:not([aria-checked="true"]):not([aria-pressed="true"]):not([data-selected="true"]):not([kind$="Active"]){background:var(--cc-button-soft-hover)!important;border-color:var(--cc-highlight)!important;}
.stApp :is([data-testid="stSegmentedControl"],[data-testid="stButtonGroup"]) button p{color:inherit!important;}
.st-key-theme_dock button{border-radius:999px!important;min-height:30px!important;padding:.24rem .75rem!important;border:0!important;}
.stApp .st-key-theme_dock button:is([aria-pressed="true"],[aria-checked="true"],[data-selected="true"]){background:var(--cc-button-primary)!important;color:#fff!important;}
.stApp .st-key-theme_dock button:is([aria-pressed="true"],[aria-checked="true"],[data-selected="true"]) p{color:#fff!important;}

/* Current Streamlit React Aria widget DOM, and legacy BaseWeb below. */
.stApp :is([data-testid="stSelectbox"],[data-testid="stMultiSelect"]) [role="group"]{
    background:var(--cc-field)!important;border:1px solid var(--cc-control)!important;
    color:var(--cc-fg)!important;border-radius:10px!important;overflow:hidden!important;box-shadow:none!important;}
.stApp :is([data-testid="stSelectbox"],[data-testid="stMultiSelect"]) [role="group"]:focus-within{
    border-color:var(--cc-highlight)!important;box-shadow:0 0 0 2px var(--cc-focus)!important;}
.stApp :is([data-testid="stSelectbox"],[data-testid="stMultiSelect"]) input[role="combobox"]{
    background:var(--cc-field)!important;color:var(--cc-fg)!important;border:0!important;box-shadow:none!important;}
.stApp :is([data-testid="stSelectbox"],[data-testid="stMultiSelect"]) button[aria-haspopup="listbox"]{
    background:var(--cc-soft)!important;color:var(--cc-highlight)!important;border:0!important;box-shadow:none!important;}
.stApp :is([data-testid="stSelectbox"],[data-testid="stMultiSelect"]) button[aria-haspopup="listbox"] svg{
    color:var(--cc-highlight)!important;fill:currentColor!important;}
html body :is(.react-aria-Popover,[data-rac][data-placement], [role="listbox"]) {
    background:var(--cc-field)!important;border-color:var(--cc-control)!important;color:var(--cc-fg)!important;}
html body [role="listbox"] {border:1px solid var(--cc-control)!important;border-radius:10px!important;}
html body [role="option"] [data-item-hl]{background:transparent!important;color:var(--cc-fg)!important;}
html body [role="option"][aria-selected="true"] [data-item-hl],html body [role="option"][data-focused="true"] [data-item-hl] {
    background:var(--cc-soft)!important;color:var(--cc-fg)!important;}
/* Native inputs, including BaseWeb selection arrows, focus borders and popover menus. */
html body :is([data-baseweb="select"],[data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="textarea"]),
html body :is([data-baseweb="select"],[data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="textarea"]) > div{
    color:var(--cc-fg)!important;background-color:var(--cc-field)!important;border-color:var(--cc-control)!important;box-shadow:none!important;}
html body [data-baseweb="select"] > div,html body [data-baseweb="input"],html body [data-baseweb="textarea"]{
    border:1px solid var(--cc-control)!important;border-radius:10px!important;overflow:hidden!important;}
html body [data-baseweb="select"] > div > div,html body [data-baseweb="select"] > div > div > div,
html body [data-baseweb="input"] > div,html body [data-baseweb="base-input"] > div{
    background:var(--cc-field)!important;color:var(--cc-fg)!important;border-color:var(--cc-control)!important;}
html body [data-baseweb="select"] > div > div:last-child,
html body [data-baseweb="select"] > div > div:last-child > div,
html body [data-baseweb="select"] > div > div:last-child > span,
html body [data-baseweb="select"] button,
html body [data-baseweb="input"] button,
html body [data-testid="stNumberInput"] button{
    background:var(--cc-soft)!important;color:var(--cc-highlight)!important;
    border-color:var(--cc-control)!important;box-shadow:none!important;}
html body [data-baseweb="select"] svg,html body [data-baseweb="input"] svg{
    background:transparent!important;color:var(--cc-highlight)!important;fill:currentColor!important;}
html body input:not([type="checkbox"]):not([type="radio"]),html body textarea{
    background:var(--cc-field)!important;color:var(--cc-fg)!important;border-color:var(--cc-control)!important;}
html body input::placeholder,html body textarea::placeholder{color:var(--cc-muted)!important;opacity:1!important;}
html body :is([data-baseweb="select"] > div,[data-baseweb="input"],[data-baseweb="textarea"]):focus-within{
    border-color:var(--cc-highlight)!important;box-shadow:0 0 0 3px var(--cc-focus)!important;}
html body [data-baseweb="tag"],html body [data-baseweb="tag"] *{background:var(--cc-soft)!important;color:var(--cc-highlight)!important;}
html body :is([data-baseweb="popover"],[data-baseweb="popover"] > div,[data-baseweb="menu"],[role="listbox"],[role="option"]){
    background:var(--cc-field)!important;color:var(--cc-fg)!important;border-color:var(--cc-control)!important;}
html body [role="option"] *{color:var(--cc-fg)!important;}
html body [role="option"]:hover,html body [role="option"][aria-selected="true"],html body [role="option"]:focus{background:var(--cc-soft)!important;color:var(--cc-fg)!important;}
.stApp [data-testid="stTooltipIcon"] svg{color:var(--cc-highlight)!important;fill:currentColor!important;}
.stApp [data-testid="stCheckbox"] label>span:first-child,
.stApp [data-testid="stRadio"] label>span:first-child{background:var(--cc-field)!important;border-color:var(--cc-control)!important;}
.stApp [data-testid="stCheckbox"] label:has(input:checked)>span:first-child,
.stApp [data-testid="stRadio"] label:has(input:checked)>span:first-child{background:var(--cc-accent)!important;border-color:var(--cc-accent)!important;}
.stApp [data-testid="stSlider"] [role="slider"]{background:var(--cc-accent)!important;color:var(--cc-fg)!important;box-shadow:0 0 0 3px var(--cc-focus)!important;}
.stApp [data-testid="stSlider"] [data-testid="stTickBar"]{color:var(--cc-muted)!important;}
.stApp [data-testid="stProgress"] [role="progressbar"]>div{background:var(--cc-border)!important;border-radius:999px!important;}
.stApp [data-testid="stProgress"] [role="progressbar"]>div>div{background:var(--cc-accent)!important;border-radius:999px!important;}

/* Consistent professional cards on every page. */
.stApp [class*="st-key-card_"],.stApp [class*="st-key-cc_development_"]{
    background:var(--cc-panel)!important;border:1px solid var(--cc-border)!important;border-radius:16px!important;
    padding:1.15rem 1.3rem!important;box-shadow:0 4px 17px var(--cc-shadow)!important;box-sizing:border-box!important;}
.stApp [data-testid="stVerticalBlockBorderWrapper"]{border-color:var(--cc-border)!important;border-radius:16px!important;}
.stApp [class*="st-key-card_group_"]{background:var(--cc-panel)!important;}
.stApp [class*="st-key-cc_development_"]{border-left:4px solid var(--cc-highlight)!important;}
.stApp [data-testid="stForm"],.stApp [data-testid="stExpander"] details{
    background:var(--cc-panel)!important;border:1px solid var(--cc-border)!important;border-radius:14px!important;box-shadow:0 3px 12px var(--cc-shadow)!important;}
.stApp [data-testid="stExpander"] summary,.stApp [data-testid="stExpander"] summary>div{
    background:var(--cc-soft)!important;color:var(--cc-fg)!important;border-radius:12px!important;}
.stApp [data-testid="stExpander"] summary:hover{color:var(--cc-highlight)!important;}
.stApp [data-testid="stMetric"]{background:var(--cc-metric)!important;border:1px solid var(--cc-border)!important;
    border-radius:12px!important;padding:14px!important;min-height:107px!important;}
.stApp [data-testid="stMetricLabel"] *{color:var(--cc-muted)!important;}
.stApp [data-testid="stAlert"],.stApp [data-testid="stAlert"] [role="alert"],
.stApp [data-testid="stAlert"] [data-baseweb="notification"],.stApp [data-testid="stAlertContainer"]{
    background:var(--cc-soft)!important;color:var(--cc-fg)!important;border-radius:11px!important;border-color:var(--cc-border)!important;}
.stApp [data-testid="stAlert"] :is(p,svg){color:var(--cc-fg)!important;}
.stApp [data-testid="stBadge"],.stApp [data-testid="stBadge"] *{background:var(--cc-soft)!important;color:var(--cc-highlight)!important;}
.cc-label{display:inline-block;padding:.38rem .75rem;border-radius:8px;font-size:.76rem;font-weight:700;letter-spacing:.02em;
    background:var(--cc-soft)!important;color:var(--cc-highlight)!important;border:1px solid var(--cc-border);}
.cc-label.cc-option{background:var(--cc-gold-soft)!important;color:var(--cc-gold)!important;}
.cc-label.cc-top,.cc-label.cc-plan{background:var(--cc-soft)!important;color:var(--cc-highlight)!important;}
.stApp :is([data-testid="stTable"],[data-testid="stVegaLiteChart"],[data-testid="stArrowVegaLiteChart"],[data-testid="stDataFrame"]){
    background:var(--cc-panel)!important;border:1px solid var(--cc-border)!important;border-radius:12px!important;
    padding:8px;max-width:100%;overflow-x:auto;box-sizing:border-box;}
.stApp [data-testid="stTable"] table{background:var(--cc-panel)!important;color:var(--cc-fg)!important;border-color:var(--cc-border)!important;}
.stApp [data-testid="stTable"] :is(th,thead){background:var(--cc-soft)!important;color:var(--cc-highlight)!important;border-color:var(--cc-border)!important;}
.stApp [data-testid="stTable"] td{background:var(--cc-panel)!important;color:var(--cc-fg)!important;border-color:var(--cc-border)!important;}

/* Meridian hero: actual text and callable widgets layered over the generated photo. */
.st-key-meridian_hero{
    min-height:430px;padding:clamp(1.5rem,3.6vw,3.75rem)!important;justify-content:center;
    border-radius:22px!important;border:1px solid var(--cc-border)!important;overflow:hidden;
    background-color:var(--cc-hero)!important;
    position:relative!important;isolation:isolate;box-shadow:0 5px 22px var(--cc-shadow);
}
.st-key-meridian_hero::after {content:"";position:absolute;inset:0;z-index:1;pointer-events:none;background:var(--cc-hero-overlay);}
.st-key-meridian_photo{position:absolute!important;top:0!important;right:0!important;bottom:0!important;width:72%!important;
    height:100%!important;z-index:0!important;pointer-events:none!important;overflow:hidden!important;}
.st-key-meridian_photo :is([data-testid="stElementContainer"],[data-testid="stImage"],[data-testid="stImageContainer"],[data-testid="stImage"]>div) {height:100%!important;width:100%!important;}
.st-key-meridian_photo img{height:100%!important;width:100%!important;max-height:none!important;object-fit:cover!important;object-position:right center!important;display:block!important;}
.st-key-meridian_hero [data-testid="stHorizontalBlock"]{position:relative;z-index:2;
}
.st-key-meridian_hero [data-testid="stHorizontalBlock"]{align-items:center!important;}
.meridian-headline{font-size:clamp(2.7rem,4.3vw,4.25rem)!important;line-height:1.065!important;letter-spacing:-.052em!important;
    font-family:"Segoe UI",Arial,sans-serif!important;font-weight:740!important;margin:0 0 .85rem!important;color:var(--cc-fg)!important;max-width:700px;}
.meridian-subtitle{font-size:clamp(1.03rem,1.35vw,1.26rem)!important;color:var(--cc-muted)!important;
    line-height:1.5!important;max-width:495px;margin:0 0 1.1rem!important;}
.st-key-meridian_hero .stButton button[kind^="primary"]{font-size:1.05rem!important;min-height:54px!important;
    padding:.8rem 1rem!important;border-radius:13px!important;}
.st-key-meridian_hero .stButton button[kind^="primary"] p{font-size:1.04rem!important;}
.meridian-preview-stack{transform:translateX(-6vw);display:flex;flex-direction:column;gap:15px;max-width:260px;margin:0 auto 0 0;}
.meridian-glass-card{background:var(--cc-glass);border:1px solid var(--cc-glass-border);border-radius:17px;
    padding:15px 16px;box-shadow:0 12px 28px var(--cc-shadow);backdrop-filter:blur(12px);}
.meridian-glass-title{display:flex;align-items:center;gap:10px;color:var(--cc-fg);font-size:1.08rem;letter-spacing:-.025em;font-weight:700;}
.meridian-glass-icon{display:inline-grid;place-items:center;width:37px;height:37px;border-radius:9px;background:var(--cc-soft);color:var(--cc-highlight);font-size:1.36rem;flex:none;}
.meridian-glass-icon.warm{background:var(--cc-gold-soft);color:var(--cc-gold);}
.meridian-glass-card p{margin:.55rem 0 .68rem!important;color:var(--cc-muted)!important;font-size:.83rem!important;}
.meridian-bars{display:grid;gap:7px;padding:1px 0 0;}
.meridian-bars i{display:block;border-radius:999px;height:6px;background:var(--cc-soft);width:100%;position:relative;}
.meridian-bars i:before{content:'';position:absolute;left:0;top:0;height:100%;width:72%;background:var(--cc-highlight);border-radius:999px;opacity:.68;}
.meridian-bars i:nth-child(2):before{width:56%;}
.meridian-bars i:nth-child(3):before{width:42%;}
.meridian-path{display:flex;align-items:center;padding:5px 0 1px;}
.meridian-path i{width:13px;height:13px;border:2px solid var(--cc-highlight);border-radius:50%;flex:none}
.meridian-path i:first-child{background:var(--cc-highlight);}
.meridian-path i:last-child{border-color:var(--cc-control);}
.meridian-path b{background:var(--cc-control);height:2px;flex:1;}
.stApp [class*="st-key-meridian_action_"]{
    background:var(--cc-panel)!important;border:1px solid var(--cc-border)!important;border-radius:16px!important;
    padding:1.3rem 1.25rem 1.05rem!important;min-height:210px;box-shadow:0 5px 18px var(--cc-shadow);
    display:flex;flex-direction:column;justify-content:space-between;}
.meridian-action-copy{display:flex;flex-direction:column;align-items:flex-start;gap:.6rem;}
.meridian-action-icon{display:inline-grid;place-items:center;background:var(--cc-soft);color:var(--cc-highlight);
    width:46px;height:46px;border-radius:12px;font-size:1.45rem;margin:0 0 .2rem;}
.meridian-action-title{font-family:"Segoe UI",Arial,sans-serif!important;font-size:1.20rem!important;letter-spacing:-.025em;font-weight:700!important;margin:0!important;line-height:1.3!important;}
.meridian-action-desc{color:var(--cc-muted)!important;font-size:.93rem!important;line-height:1.55!important;min-height:2.9rem;margin:0!important;}


@media(max-width:1100px){
 .meridian-headline{font-size:clamp(2.2rem,4vw,3.25rem)!important;}
 .st-key-meridian_hero{min-height:385px!important;}
 .meridian-preview-stack{max-width:215px;transform:translateX(-1.7vw);}
}
@media(max-width:760px){
 .stApp .block-container{padding:3.7rem .95rem 2rem;}
 .st-key-theme_dock{right:.45rem!important;}
 .st-key-meridian_hero{padding:1.55rem!important;min-height:315px!important;}
 .st-key-meridian_hero::after{background:var(--cc-mobile-overlay)!important;}
 .st-key-meridian_photo{width:100%!important;}
 .meridian-headline{font-size:clamp(2.05rem,7vw,3rem)!important;}
 .meridian-preview-stack{display:none!important}
 .stApp [class*="st-key-meridian_action_"]{min-height:0!important;padding:1rem!important;}
 .meridian-action-desc{min-height:0!important;}
}
@media(prefers-reduced-motion:reduce){.stApp *, .stApp *::before,.stApp *::after{scroll-behavior:auto!important;transition:none!important;}.stApp [data-testid="stMain"] button:hover{transform:none!important;}}
"""

def themed_bar_chart(rows, category, measures, theme):
    """The chart legend, axes and background respect the active UI palette."""
    import altair as alt
    p = PALETTES.get(theme, PALETTES['Light'])
    chart = (
        alt.Chart(alt.Data(values=rows))
        .transform_fold(measures,as_=['Series','Value'])
        .mark_bar(cornerRadiusEnd=3)
        .encode(
            y=alt.Y(f'{category}:N',title=None,sort=None),
            yOffset=alt.YOffset('Series:N',sort=measures),
            x=alt.X('Value:Q',title=None),
            color=alt.Color('Series:N',sort=measures,scale=alt.Scale(domain=measures,range=[p['highlight'],p['chart2']]),legend=alt.Legend(title=None,orient='top')),
            tooltip=[alt.Tooltip(f'{category}:N'),alt.Tooltip('Series:N'),alt.Tooltip('Value:Q',format='.3~g')]
        )
        .properties(height=max(170,25*len(rows)),background=p['panel'])
        .configure_view(stroke=None)
        .configure_axis(labelColor=p['fg'],titleColor=p['fg'],gridColor=p['border'],domainColor=p['border'],tickColor=p['border'],labelFontSize=11)
        .configure_legend(labelColor=p['fg'],titleColor=p['fg'])
    )
    return chart
