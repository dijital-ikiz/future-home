"""Arayüz görünümü: CSS ve HTML parçaları (hesap yapmaz)."""

from html import escape

INK = "#0f172a"
YELLOW = "#ffc933"
ORANGE = "#ffc933"   # en çok tüketen (sarı)
SEG_ALPHA = [0.95, 0.7, 0.5, 0.36, 0.26, 0.18]


# --- Simgeler: tek stil (24x24, 1.75 çizgi, köşeleri yuvarlak) --------------
_ICON_PATHS = {
    "snow": "M12 2v20M3.3 7l17.4 10M3.3 17 20.7 7",
    "flame": "M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.4-.5-2-1-3-1.1-2.1-.2-4 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.2.4-2.300 1-3a2.500 2.500 0 0 0 2.500 2.500z",
    "bulb": "M15 14c.2-1 .7-1.700 1.500-2.500 1-.9 1.500-2.200 1.500-3.500A6 6 0 0 0 6 8c0 1 .2 2.200 1.500 3.500.7.7 1.300 1.500 1.500 2.500M9 18h6M10 22h4",
    "fridge": "M7 2h10a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zM5 10h14M9 6v1M9 14v3",
    "tv": "M4 3h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM8 21h8M12 17v4",
    "washer": "M5 2h14a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zM12 9a5 5 0 1 0 0 10 5 5 0 0 0 0-10zM7 5.500h.01",
    "wind": "M17.700 7.700a2.500 2.500 0 1 1 1.800 4.300H2M9.600 4.600A2 2 0 1 1 11 8H2M12.600 19.400A2 2 0 1 0 14 16H2",
    "utensils": "M3 2v7a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V2M7 2v20M21 15V2a5 5 0 0 0-5 5v6a2 2 0 0 0 2 2h3zM21 15v7",
    "oven": "M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM3 8h18M7 5.500h.01M11 5.500h.01M7 12h10v6H7z",
    "laptop": "M20 16V7a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v9M20 16H4M20 16l1.300 2.600a1 1 0 0 1-.9 1.400H3.600a1 1 0 0 1-.9-1.400L4 16",
    "wifi": "M5 12.550a11 11 0 0 1 14.080 0M1.420 9a16 16 0 0 1 21.160 0M8.530 16.110a6 6 0 0 1 6.950 0M12 20h.01",
    "droplet": "M12 22a7 7 0 0 0 7-7c0-2-1-3.900-3-5.500S12.500 5.500 12 3c-.5 2.500-2 4.900-4 6.500C6 11.100 5 13 5 15a7 7 0 0 0 7 7z",
    "coffee": "M10 2v2M14 2v2M16 8a1 1 0 0 1 1 1v8a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V9a1 1 0 0 1 1-1h14a4 4 0 1 1 0 8h-1",
    "zap": "M13 2 3 14h9l-1 8 10-12h-9l1-8z",
    "plug": "M12 22v-5M9 8V2M15 8V2M18 8v5a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4V8z",
    "sliders": "M4 21v-7M4 10V3M12 21v-9M12 8V3M20 21v-5M20 12V3M1 14h6M9 8h6M17 16h6",
    "spark": "M12 3l1.900 5.100L19 10l-5.100 1.900L12 17l-1.900-5.100L5 10l5.100-1.900zM19 17l.8 2.200L22 20l-2.200.8L19 23l-.8-2.200L16 20l2.200-.8z",
    "users": "M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM22 21v-2a4 4 0 0 0-3-3.900M16 3.100a4 4 0 0 1 0 7.800",
    "chart": "M3 3v18h18M7 15l4-4 3 3 6-6",
}

# Cihaz adında geçen kelimeye göre simge. Sıra önemli: ilk eşleşen kullanılır.
ICON_RULES = [
    ("klima", "snow"), ("kettle", "coffee"), ("ısıtıcı", "flame"), ("ampul", "bulb"),
    ("buzdolab", "fridge"), ("televizyon", "tv"), ("kurutma", "wind"), ("çamaşır", "washer"),
    ("bulaşık", "utensils"), ("mikrodalga", "oven"), ("fırın", "oven"), ("saç", "wind"),
    ("bilgisayar", "laptop"), ("modem", "wifi"), ("şofben", "droplet"),
]


def device_icon_key(name):
    lowered = name.lower()
    for word, key in ICON_RULES:
        if word in lowered:
            return key
    return "plug"


def svg_icon(key, size=22):
    """Satır içi SVG simge; rengi çevresindeki metinden (currentColor) alır."""
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="1.75" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true"><path d="{_ICON_PATHS[key]}"/></svg>'
    )


def device_icon(name, size=22):
    return svg_icon(device_icon_key(name), size)



CSS = """
<style>
:root{--ink:#0f172a;--ink-2:#1b2437;--canvas:#f3f4f7;--card:#fff;--line:#e4e7ee;--muted:#5b6578;--lime:#ffc933;--orange:#ffc933;--canvas:#eceef2;
--green:#0f7b4f;--green-soft:#e3f5ec;--red:#c0352b;--red-soft:#fdeceb;--ease:cubic-bezier(.2,0,0,1);
--shadow:0 1px 2px rgba(15,23,42,.04),0 8px 24px rgba(15,23,42,.05)}
html{-webkit-font-smoothing:antialiased}
.block-container{padding-top:1.75rem;max-width:1180px}
header[data-testid="stHeader"]{background:transparent}
h1,h2,h3,h4{letter-spacing:-.02em;font-weight:700}
h4{font-size:1.1rem}
:focus-visible{outline:2px solid var(--ink)!important;outline-offset:2px}
::selection{background:var(--lime);color:var(--ink)}
.fh-num,[data-testid="stMetricValue"]{font-variant-numeric:tabular-nums}

/* kenar çubuğu (koyu) */
[data-testid="stSidebar"] h3{color:#fff;font-size:1.05rem}
[data-testid="stSidebar"] .stButton>button{background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.14);color:#e6eaf2}
[data-testid="stSidebar"] .stButton>button:hover{background:rgba(255,255,255,.12);border-color:rgba(255,255,255,.3)}
[data-testid="stSidebar"] .stButton>button:disabled{opacity:.4}
[data-testid="stSidebar"] [data-baseweb="input"]{background:rgba(255,255,255,.07)}

/* üst: başlık + fatura kartı */
.fh-brand{display:flex;align-items:center;gap:10px;margin-bottom:14px}
.fh-brand b{width:36px;height:36px;border-radius:11px;background:var(--ink);color:var(--lime);display:grid;place-items:center}
.fh-brand span{font-weight:800;font-size:1.25rem;letter-spacing:-.025em}
.fh-bill{position:relative;overflow:hidden;background:var(--ink);color:#fff;border-radius:24px;padding:28px 30px 24px;margin-bottom:1.25rem;box-shadow:var(--shadow)}
.fh-bill::before{content:"";position:absolute;width:380px;height:380px;right:-90px;top:-190px;border-radius:50%;background:radial-gradient(circle,rgba(255,201,51,.34),rgba(255,201,51,0) 68%)}
.fh-bill>*{position:relative}
.fh-bill-top{display:flex;justify-content:space-between;gap:24px;align-items:flex-end;flex-wrap:wrap}
.fh-bill .lab{color:#aab3c5;font-size:.9rem}
.fh-bill .big{font-size:clamp(2.6rem,6vw,4rem);font-weight:800;line-height:1.05;letter-spacing:-.04em;font-variant-numeric:tabular-nums}
.fh-bill .big small{font-size:1.4rem;font-weight:600;color:var(--lime);margin-left:8px;letter-spacing:0}
.fh-bill .say{margin-top:6px;color:#dfe5f1;font-size:1.02rem;max-width:44ch;text-wrap:pretty}
.fh-bill .say b{color:#fff}
.fh-mini{display:flex;gap:10px;flex-wrap:wrap}
.fh-mini div{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14);border-radius:14px;padding:10px 16px;min-width:118px}
.fh-mini b{display:block;font-size:1.2rem;font-weight:700;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.fh-mini span{color:#aab3c5;font-size:.8rem}
.fh-strip{display:flex;height:14px;gap:3px;border-radius:999px;overflow:hidden;margin-top:24px}
.fh-strip span{display:block;height:100%;min-width:4px;border-radius:3px;transition:opacity .15s var(--ease)}
.fh-strip:hover span{opacity:.5}.fh-strip span:hover{opacity:1}
.fh-legend{display:flex;flex-wrap:wrap;gap:4px 18px;margin-top:12px;font-size:.84rem;color:#c3cadb}
.fh-legend i{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:7px}
@media(max-width:700px){.fh-bill{padding:22px 20px}}

/* sekmeler */
.stTabs [role="tablist"]{gap:6px;border-bottom:1px solid var(--line)}
.stTabs [role="tab"]{padding:12px 16px!important;height:auto}
.stTabs [role="tab"] p{font-weight:700;color:var(--muted)}
.stTabs [role="tab"][aria-selected="true"] p{color:var(--ink)}
.stTabs [data-baseweb="tab-highlight"]{background:var(--ink);height:3px;border-radius:3px}
.stTabs [data-baseweb="tab-border"]{display:none}

/* kartlar */
[class*="st-key-card"]{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:24px 26px;box-shadow:var(--shadow)}

/* öneri kartı */
.fh-tip{display:flex;gap:16px;align-items:center;background:var(--lime);color:var(--ink);border-radius:20px;padding:18px 22px;margin-bottom:1rem}
.fh-tip .ic{width:44px;height:44px;border-radius:13px;background:var(--ink);color:var(--lime);display:grid;place-items:center;flex-shrink:0}
.fh-tip b{font-size:1.05rem;display:block;line-height:1.35}
.fh-tip span{font-size:.92rem;color:#3a2c00}

/* cihaz satırları */
.fh-rows-head{display:flex;justify-content:space-between;align-items:baseline}
.fh-rows-head span{color:var(--muted);font-size:.88rem}
[class*="st-key-row-"][class*="-off"] .fh-who,[class*="st-key-row-"][class*="-off"] .fh-bar,[class*="st-key-row-"][class*="-off"] .fh-val{opacity:.4}
[class*="st-key-row-"]{border-top:1px solid var(--line);padding:10px 4px;border-radius:14px;transition:background .15s var(--ease)}
[class*="st-key-row-"]:hover{background:#f7f8fb}
[class*="st-key-row-0"]{border-top:none}
.fh-who{display:flex;align-items:center;gap:14px}
.fh-icon{width:44px;height:44px;border-radius:13px;background:#eef1f7;color:var(--ink);display:grid;place-items:center;flex-shrink:0}
.top .fh-icon{background:#fff1c2;color:#3a2c00}
.fh-name{font-weight:700;line-height:1.3}
.fh-meta{color:var(--muted);font-size:.85rem}
.fh-bar{height:8px;background:#eceff5;border-radius:999px;overflow:hidden}
.fh-bar span{display:block;height:100%;border-radius:999px;background:var(--ink)}
.top .fh-bar span{background:var(--lime)}
.fh-bar-lab{color:var(--muted);font-size:.8rem;margin-top:4px}
.fh-val{text-align:right;font-weight:700;letter-spacing:-.02em;font-variant-numeric:tabular-nums;line-height:1.25}
.fh-val small{display:block;color:var(--muted);font-weight:500;font-size:.78rem;letter-spacing:0}

/* ekleme önizlemesi, boş durum */
.fh-preview{background:var(--ink);color:#fff;border-radius:20px;padding:22px 24px;height:100%}
.fh-preview .label{color:#aab3c5;font-size:.9rem}
.fh-preview .value{font-size:2rem;font-weight:800;letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.fh-preview .value small{font-size:1rem;color:var(--lime);margin-left:4px}
.fh-preview .sub{color:#dfe5f1;font-variant-numeric:tabular-nums}
.fh-empty{text-align:center;padding:26px 12px 8px;max-width:460px;margin:0 auto}
.fh-empty .fh-icon{width:56px;height:56px;margin:0 auto 12px;background:var(--ink);color:var(--lime)}
.fh-empty h3{margin:.2rem 0 .35rem}.fh-empty p{color:var(--muted);text-wrap:pretty}

/* senaryo sonucu */
.fh-result{border-radius:20px;padding:20px 22px;margin-bottom:12px}
.fh-result .headline{font-size:1.5rem;font-weight:800;letter-spacing:-.03em;line-height:1.2;display:flex;gap:8px;align-items:center}
.fh-result .detail{margin-top:4px;font-variant-numeric:tabular-nums}
.fh-result.good{background:var(--green-soft);color:#0a5a3a}.fh-result.bad{background:var(--red-soft);color:#8d251d}.fh-result.neutral{background:#eef1f7;color:#3b4660}
[data-testid="stMetric"]{background:#f7f8fb;border:1px solid var(--line);border-radius:16px;padding:14px 18px}
[data-testid="stMetricValue"]{font-weight:800;letter-spacing:-.03em}
[data-testid="stMetricValue"]>div,[data-testid="stMetricLabel"] p{white-space:normal;overflow:visible;text-overflow:clip}

.stButton>button,[data-testid="stPopover"] button{font-weight:600;transition:background-color .15s var(--ease),scale .15s var(--ease)}
.stButton>button:not(:disabled):active{scale:.97}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{transition-duration:.01ms!important}}
/* v2: çipler, anahtarlar, hızlı erişim kartları, kadran */
.stApp{background:var(--canvas)}
[data-testid="stSidebar"]{background:#12141a}
[data-testid="stSidebar"] .stButton>button{border-radius:999px}
[data-testid="stBaseButton-primary"]{background:var(--lime)!important;color:#2a2000!important;border:0!important}
[data-testid="stBaseButton-primary"]:hover{background:#ffd75e!important}
[data-testid="stButtonGroup"] button{border-radius:999px!important;background:#fff!important;border:0!important;box-shadow:var(--shadow);font-weight:600;padding:8px 18px!important}
[data-testid="stButtonGroup"] button[aria-checked="true"],[data-testid="stButtonGroup"] button[aria-pressed="true"],[data-testid="stButtonGroup"] button[kind="pillsActive"],[data-testid="stButtonGroup"] button[data-testid="stBaseButton-pillsActive"]{background:var(--ink)!important;color:#fff!important}
[data-testid="stButtonGroup"] button[data-testid="stBaseButton-pillsActive"] p{color:#fff!important}
[class*="st-key-qa-"]{background:#f4f5f8;border:2px solid transparent;border-radius:20px;padding:16px;transition:background .2s var(--ease)}
[class*="st-key-qa-"]:hover{background:#eceff5}
.fh-tile{height:84px;border-radius:14px;background:#fff;display:grid;place-items:center;color:var(--ink);margin-bottom:12px}
.fh-tile svg{stroke-width:1.4}
[class*="st-key-qa-0"] .fh-tile{background:#fff1c2}
.fh-qrow{display:flex;justify-content:space-between;align-items:baseline;margin-top:10px}
.fh-qrow b{font-size:1.2rem;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.fh-qrow b small{font-size:.75rem;color:var(--muted);margin-left:3px;font-weight:600}
.fh-qrow span{color:var(--muted);font-size:.85rem;font-variant-numeric:tabular-nums}
.fh-dial{position:relative;width:100%;max-width:280px;margin:0 auto;aspect-ratio:1}
.fh-dial svg{width:100%;height:100%;overflow:visible}
.fh-dial .mid{position:absolute;inset:0;display:grid;place-content:center;text-align:center}
.fh-dial .mid b{font-size:3.2rem;font-weight:800;line-height:1;letter-spacing:-.04em;font-variant-numeric:tabular-nums}
.fh-dial .mid span{color:var(--muted);font-size:.9rem;margin-top:6px}
.fh-dial .mid em{font-style:normal;color:var(--muted);font-size:.82rem;margin-bottom:6px}
[data-testid="stCheckbox"] label[data-baseweb="checkbox"]:has(input:checked)>div:first-child{background:var(--lime)!important}
[data-testid="stCheckbox"] label[data-baseweb="checkbox"]:has(input:checked)>div:first-child>div{background:#fff!important}
[class*="st-key-card"] [data-testid="stSlider"] [role="slider"]{background:#fff;border:3px solid var(--ink)}
[class*="st-key-sug-"]{border-top:1px solid var(--line);padding:8px 4px;border-radius:14px}
[class*="st-key-sug-0"]{border-top:none}
[class*="st-key-sug-"] p{margin:0}

/* kenar çubuğu: hesap kartı */
.fh-acc{display:flex;align-items:center;gap:12px;margin:4px 0 14px}
.fh-av{width:40px;height:40px;border-radius:50%;background:var(--lime);color:var(--ink);display:grid;place-items:center;font-weight:800;font-size:1.05rem;flex-shrink:0;text-transform:uppercase}
.fh-acc b{display:block;color:#fff;font-size:1rem;line-height:1.2}
.fh-acc span{color:#aab3c5;font-size:.84rem}
.fh-role{display:inline-block;font-style:normal;margin-left:6px;padding:1px 8px;border-radius:999px;background:rgba(255,201,51,.16);color:var(--lime);font-size:.72rem;font-weight:700;vertical-align:1px}
.fh-side-lab{color:#8e98ad;font-size:.75rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;margin:6px 0 6px}
.fh-members{display:flex;flex-wrap:wrap;gap:6px;margin:2px 0 14px}
.fh-members span{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.1);border-radius:999px;padding:3px 10px 3px 3px;color:#dfe5f1;font-size:.82rem}
.fh-members i{width:20px;height:20px;border-radius:50%;background:rgba(255,255,255,.14);display:grid;place-items:center;font-style:normal;font-size:.7rem;font-weight:800;text-transform:uppercase}
[data-testid="stSidebar"] [data-testid="stCode"] pre{background:rgba(255,201,51,.1)!important;border:1px dashed rgba(255,201,51,.45);border-radius:12px}
[data-testid="stSidebar"] [data-testid="stCode"] pre,[data-testid="stSidebar"] [data-testid="stCode"] pre *{color:var(--lime)!important;font-size:1.15rem;letter-spacing:.22em;font-weight:700}

@media(max-width:700px){.fh-mini{display:grid;grid-template-columns:repeat(3,1fr);width:100%}.fh-mini div{min-width:0;padding:10px 12px}}
.fh-save{color:var(--green);font-weight:800;font-size:1.05rem;line-height:1.2}
.fh-save small{display:block;color:var(--muted);font-weight:500;font-size:.8rem}
</style>"""


CATS = ["Tümü", "İklimlendirme", "Mutfak", "Eğlence ve ağ", "Ev işleri"]
_CAT_RULES = [("klima", 1), ("ısıtıcı", 1), ("şofben", 1), ("buzdolab", 2), ("fırın", 2), ("mikrodalga", 2),
              ("kettle", 2), ("bulaşık", 2), ("televizyon", 3), ("bilgisayar", 3), ("modem", 3)]


def category_of(name):
    """Cihaz adından kategori sırası (CATS indeksi); bulunamazsa 'Ev işleri'."""
    lowered = name.lower()
    for word, idx in _CAT_RULES:
        if word in lowered:
            return idx
    return 4


def qcard_html(name, power_w, hours, kwh, share):
    return (f'<div class="fh-tile">{device_icon(name, 40)}</div>'
            f'<div class="fh-name">{escape(name)}</div>'
            f'<div class="fh-meta">{power_w:g} W · {hours:g} saat/gün</div>'
            f'<div class="fh-qrow"><b>{kwh:.1f}<small>kWh/ay</small></b><span>%{share:.0f}</span></div>')


def gauge_html(hours, current, name):
    """Kadran görünümü (yalnızca gösterim); değeri altındaki kaydırıcı belirler."""
    import math
    cx = cy = 150
    r, a0, sweep = 108, 135, 270
    pt = lambda a, rad: (cx + rad * math.cos(math.radians(a)), cy + rad * math.sin(math.radians(a)))
    ang = a0 + hours / 24 * sweep
    x1, y1 = pt(a0, r)
    x2, y2 = pt(ang, r)
    xe, ye = pt(a0 + sweep, r)
    track = f"M{x1:.1f} {y1:.1f}A{r} {r} 0 1 1 {xe:.1f} {ye:.1f}"
    val = f"M{x1:.1f} {y1:.1f}A{r} {r} 0 {1 if ang - a0 > 180 else 0} 1 {x2:.1f} {y2:.1f}" if hours > 0 else ""
    ticks = ""
    for i in range(49):
        a = a0 + i / 48 * sweep
        p1, p2 = pt(a, 128), pt(a, 144 if i % 6 == 0 else 138)
        color = "#ffc933" if a <= ang + 0.01 else "#cfd3dc"
        ticks += (f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{color}" '
                  f'stroke-width="{3 if i % 6 == 0 else 2}" stroke-linecap="round"/>')
    shown = f"{hours:g}"
    return ('<div class="fh-dial" role="img" aria-label="' + escape(f"{name}: günde {shown} saat") + '">'
            f'<svg viewBox="0 0 300 300" aria-hidden="true">{ticks}<path d="{track}" fill="none" stroke="#e7e9ee" '
            'stroke-width="10" stroke-linecap="round"/>'
            + (f'<path d="{val}" fill="none" stroke="#ffc933" stroke-width="10" stroke-linecap="round"/>' if val else "")
            + f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="13" fill="#fff" stroke="#12141a" stroke-width="3"/></svg>'
            f'<div class="mid"><em>şu an {current:g} saat</em><b>{shown}</b><span>saat / gün</span></div></div>')


def rank_style(i, total):
    """Şerit dilimi rengi: en çok tüketen turuncu, diğerleri beyazın tonları."""
    if i == 0:
        return f"background:{ORANGE}"
    return f"background:rgba(255,255,255,{SEG_ALPHA[min(i - 1, len(SEG_ALPHA) - 1)]})"


def account_html(username, home_name, role_name):
    """Kenar çubuğunun üstündeki kullanıcı kartı."""
    return (f'<div class="fh-acc"><div class="fh-av">{escape(username[:1])}</div>'
            f'<div><b>{escape(username)}</b><span>{escape(home_name)}<em class="fh-role">{escape(role_name)}</em>'
            '</span></div></div>')


def members_html(members):
    """members: [(ad, rol adı)]"""
    chips = "".join(f'<span><i>{escape(n[:1])}</i>{escape(n)} · {escape(r)}</span>' for n, r in members)
    return f'<div class="fh-side-lab">Ev halkı</div><div class="fh-members">{chips}</div>'


LOGIN_CSS = """
<style>
/* giriş ekranı: koyu, hareketli arka plan */
.stApp{background:#070b14;color:#e6eaf2}
.stApp::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;
 background-image:linear-gradient(rgba(255,255,255,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.045) 1px,transparent 1px);
 background-size:56px 56px;-webkit-mask-image:radial-gradient(ellipse 80% 70% at 50% 40%,#000 30%,transparent 75%);mask-image:radial-gradient(ellipse 80% 70% at 50% 40%,#000 30%,transparent 75%);
 animation:fhGrid 24s linear infinite}
.stApp::after{content:"";position:fixed;inset:-20%;pointer-events:none;z-index:0;filter:blur(60px);opacity:.9;
 background:radial-gradient(28% 32% at 22% 28%,rgba(255,201,51,.30),transparent 70%),radial-gradient(30% 34% at 78% 72%,rgba(79,70,229,.32),transparent 70%),radial-gradient(22% 26% at 70% 18%,rgba(34,211,238,.18),transparent 70%);
 animation:fhAurora 22s ease-in-out infinite alternate}
@keyframes fhGrid{to{background-position:56px 56px,56px 56px}}
@keyframes fhAurora{0%{transform:translate(0,0) rotate(0)}50%{transform:translate(4%,-3%) rotate(8deg)}100%{transform:translate(-4%,3%) rotate(-6deg)}}
[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:transparent}
.block-container{position:relative;z-index:1;max-width:1220px;padding-top:2.5rem;padding-bottom:2rem}
header[data-testid="stHeader"]{background:transparent}

.st-key-login-hero{background:transparent;padding:8px 8px 0}
.fh-lh{position:relative}
.fh-lh>*{animation:fhRise .7s var(--ease) both}
.fh-lh>*:nth-child(2){animation-delay:.08s}.fh-lh>*:nth-child(3){animation-delay:.16s}
.fh-lh>*:nth-child(4){animation-delay:.24s}.fh-lh>*:nth-child(5){animation-delay:.32s}.fh-lh>*:nth-child(6){animation-delay:.4s}
@keyframes fhRise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
.fh-lh .fh-brand span{color:#fff}
.fh-lh .fh-brand b{background:var(--lime);color:var(--ink);box-shadow:0 0 0 0 rgba(255,201,51,.5);animation:fhGlow 3s ease-in-out infinite}
@keyframes fhGlow{50%{box-shadow:0 0 28px 4px rgba(255,201,51,.45)}}
.fh-eyebrow{display:inline-flex;align-items:center;gap:8px;margin-top:30px;padding:6px 13px;border-radius:999px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.12);color:#dfe5f1;font-size:.82rem;font-weight:600;backdrop-filter:blur(6px)}
.fh-eyebrow i{width:7px;height:7px;border-radius:50%;background:#4ade80;animation:fhPulse 2s infinite}
@keyframes fhPulse{0%{box-shadow:0 0 0 0 rgba(74,222,128,.6)}70%{box-shadow:0 0 0 8px rgba(74,222,128,0)}100%{box-shadow:0 0 0 0 rgba(74,222,128,0)}}
.fh-lh h1{color:#fff;font-size:clamp(2.1rem,3.6vw,3.2rem);line-height:1.04;letter-spacing:-.045em;font-weight:800;margin:16px 0 14px;padding:0}
.fh-lh h1 em{font-style:normal;background:linear-gradient(90deg,#ffc933,#fff1b8,#ffc933);background-size:200% auto;-webkit-background-clip:text;background-clip:text;color:transparent;animation:fhShine 5s linear infinite}
@keyframes fhShine{to{background-position:200% center}}
.fh-lh p.lead{color:#9ea8bd;font-size:1.05rem;max-width:46ch;margin:0 0 22px}
.fh-viz{position:relative;display:flex;align-items:flex-end;gap:7px;height:78px;padding:12px 16px;border-radius:18px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.09);margin-bottom:16px;overflow:hidden;backdrop-filter:blur(8px)}
.fh-viz::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,transparent,rgba(255,255,255,.08),transparent);transform:translateX(-100%);animation:fhSweep 4s ease-in-out infinite}
@keyframes fhSweep{60%,100%{transform:translateX(100%)}}
.fh-viz span{flex:1;border-radius:6px 6px 3px 3px;background:rgba(255,255,255,.2);transform-origin:bottom;animation:fhBar 2.6s ease-in-out infinite alternate}
.fh-viz span:nth-child(3n){background:linear-gradient(180deg,#ffe28a,#ffc933);box-shadow:0 0 14px rgba(255,201,51,.35)}
.fh-viz span:nth-child(odd){animation-duration:3.1s}
.fh-viz span:nth-child(4n){animation-duration:2.2s}
@keyframes fhBar{from{transform:scaleY(.3)}to{transform:scaleY(1)}}
.fh-feats{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.fh-feat{display:flex;gap:12px;align-items:center;padding:12px;border-radius:14px;background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.08);backdrop-filter:blur(8px);transition:background .25s var(--ease),transform .25s var(--ease),border-color .25s var(--ease)}
.fh-feat:hover{background:rgba(255,255,255,.07);border-color:rgba(255,201,51,.35);transform:translateY(-3px)}
.fh-feat .ic{width:36px;height:36px;border-radius:11px;background:rgba(255,201,51,.12);color:var(--lime);display:grid;place-items:center;flex-shrink:0}
.fh-feat b{display:block;font-size:.92rem;color:#fff}
.fh-feat span{display:block;font-size:.78rem;color:#8c97ad;line-height:1.3}

/* form kartı: dönen ışıklı kenar */
.st-key-card-login{position:relative;isolation:isolate;padding:34px 34px 28px;border-radius:26px;border:none;background:#fff;
 box-shadow:0 30px 80px -20px rgba(0,0,0,.6);animation:fhRise .7s .15s var(--ease) both;overflow:visible}
.st-key-card-login::before{content:"";position:absolute;inset:-1.5px;border-radius:27.5px;z-index:-1;
 background:conic-gradient(from var(--fh-a),rgba(255,201,51,0) 0deg,#ffc933 60deg,rgba(79,70,229,.9) 140deg,rgba(255,201,51,0) 220deg);animation:fhSpin 6s linear infinite}
.st-key-card-login::after{content:"";position:absolute;inset:0;border-radius:26px;z-index:-1;background:#fff}
@property --fh-a{syntax:"<angle>";initial-value:0deg;inherits:false}
@keyframes fhSpin{to{--fh-a:360deg}}
.st-key-card-login{color:var(--ink)}
.fh-form-head h2{font-size:1.75rem;letter-spacing:-.035em;margin:0 0 4px;padding:0;color:var(--ink)}
.fh-form-head p{color:var(--muted);margin:0 0 18px}
.st-key-card-login [data-testid="stFormSubmitButton"] button{height:48px;font-weight:700;transition:transform .15s var(--ease),box-shadow .15s var(--ease)}
.st-key-card-login [data-testid="stFormSubmitButton"] button:hover{transform:translateY(-1px);box-shadow:0 12px 26px -10px rgba(15,23,42,.7)}
.fh-or{display:flex;align-items:center;gap:12px;color:var(--muted);font-size:.8rem;margin:8px 0 10px}
.fh-or::before,.fh-or::after{content:"";flex:1;height:1px;background:var(--line)}
.st-key-demo_login button{height:46px;border:1.5px dashed #d8b23c;background:#fffaf0;font-weight:700;transition:background .2s var(--ease),transform .15s var(--ease)}
.st-key-demo_login button:hover{background:#fff3d1;border-color:#c99a14;transform:translateY(-1px)}

/* ev kurma ekranı da aynı koyu sahnede */
.st-key-card-setup{max-width:480px;margin:6vh auto 0;padding:34px;border-radius:26px;border:none;background:#fff;box-shadow:0 30px 80px -20px rgba(0,0,0,.6);animation:fhRise .6s var(--ease) both}
.st-key-card-setup,.st-key-card-setup p,.st-key-card-setup h4,.st-key-card-setup .fh-brand span,.st-key-card-login .fh-brand span{color:var(--ink)}
.st-key-card-setup [data-testid="stMarkdownContainer"] p{color:var(--muted)}
.st-key-card-setup [data-testid="stFormSubmitButton"] p{color:#fff}
.st-key-card-setup .stButton p,.st-key-card-setup label p{color:var(--ink)}
.st-key-card-setup .stButton button{color:var(--ink);border-color:var(--line)}

@media(max-width:900px){.block-container{padding-top:1rem}.fh-viz,.fh-feats,.fh-lh p.lead{display:none}.fh-eyebrow{margin-top:14px}.fh-lh h1{font-size:1.85rem;margin-bottom:4px}.st-key-card-login{padding:24px 20px}}
@media (prefers-reduced-motion:reduce){.stApp::before,.stApp::after,.fh-lh>*,.fh-lh .fh-brand b,.fh-eyebrow i,.fh-lh h1 em,.fh-viz::after,.fh-viz span,.st-key-card-login,.st-key-card-login::before,.st-key-card-setup{animation:none}}
</style>
"""

FEATURES = [
    ("chart", "Cihaz cihaz fatura", "Aylık tüketimin nereye gittiğini görün."),
    ("sliders", "Önce deneyin", "Değişikliği yapmadan tasarrufu hesaplayın."),
    ("spark", "Yapay zekâ yorumu", "Tüketiminiz sade bir dille açıklanır."),
    ("users", "Ev halkıyla ortak", "Tek kodla aynı evi birlikte yönetin."),
]


def login_hero_html():
    """Giriş ekranının sol tarafı: tanıtım, hareketli grafik, özellikler."""
    bars = "".join(f'<span style="height:{h}%;animation-delay:-{d}s"></span>'
                   for h, d in [(55, .2), (80, 1.1), (100, .6), (45, 1.6), (70, .9), (95, .3), (60, 1.3),
                                (85, .5), (40, 1.8), (75, .1), (100, 1.2), (50, .7), (65, 1.5), (90, .4)])
    feats = "".join(f'<div class="fh-feat"><div class="ic">{svg_icon(k, 18)}</div><div><b>{t}</b>'
                    f'<span>{d}</span></div></div>' for k, t, d in FEATURES)
    return (f'<div class="fh-lh">{brand_html()}'
            '<div class="fh-eyebrow"><i></i>Evinizin dijital ikizi</div>'
            '<h1>Faturanız nereye gidiyor?<br><em>Görün, deneyin, tasarruf edin.</em></h1>'
            '<p class="lead">Cihazlarınızı ekleyin; Future Home aylık tüketimi hesaplar, '
            'değişiklikleri önceden dener ve sonuçları yapay zekâyla yorumlar.</p>'
            f'<div class="fh-viz" aria-hidden="true">{bars}</div><div class="fh-feats">{feats}</div></div>')


def form_head_html(title, text):
    return f'<div class="fh-form-head"><h2>{escape(title)}</h2><p>{escape(text)}</p></div>'


def brand_html():
    return f'<div class="fh-brand"><b>{svg_icon("zap", 20)}</b><span>Future Home</span></div>'


def hero_html(bill, kwh, daily, count, shares, say):
    """Üst bant: marka, fatura, özet kutuları, tüketim şeridi.

    shares: [(ad, pay %)] büyükten küçüğe. say: tek cümlelik açıklama (HTML kabul eder).
    """
    brand = brand_html()
    mini = "".join(f"<div><b>{v}</b><span>{l}</span></div>" for v, l in
                   [(kwh, "kWh / ay"), (daily, "kWh / gün"), (count, "cihaz")])
    strip = legend = ""
    if shares:
        strip = '<div class="fh-strip" role="img" aria-label="Tüketimin cihazlara dağılımı">' + "".join(
            f'<span style="width:{max(p, .6):.2f}%;{rank_style(i, len(shares))}" title="{escape(n)}: %{p:.0f}"></span>'
            for i, (n, p) in enumerate(shares)) + "</div>"
        legend = '<div class="fh-legend">' + "".join(
            f'<span><i style="{rank_style(i, len(shares))}"></i>{escape(n)} %{p:.0f}</span>'
            for i, (n, p) in enumerate(shares[:4])) + (
            f"<span>+{len(shares) - 4} cihaz</span>" if len(shares) > 4 else "") + "</div>"
    return (brand + '<div class="fh-bill"><div class="fh-bill-top"><div>'
            f'<div class="lab">Tahmini aylık fatura</div><div class="big">{bill}<small>TL</small></div>'
            f'<div class="say">{say}</div></div><div class="fh-mini">{mini}</div></div>{strip}{legend}</div>')


def tip_html(title, text):
    return (f'<div class="fh-tip"><div class="ic">{svg_icon("bulb", 22)}</div>'
            f'<div><b>{escape(title)}</b><span>{escape(text)}</span></div></div>')


def row_name_html(name, power_w, hours, top=False, days=7, room=None):
    days_text = f" · haftada {days:g} gün" if days < 7 else ""
    room_text = f" · {escape(room)}" if room else ""
    return (f'<div class="fh-who {"top" if top else ""}"><div class="fh-icon">{device_icon(name)}</div>'
            f'<div><div class="fh-name">{escape(name)}</div>'
            f'<div class="fh-meta">{power_w:g} W · {hours:g} saat/gün{days_text}{room_text}</div></div></div>')


def row_bar_html(share, rel, top=False):
    """rel: en büyük cihaza göre uzunluk (0-100); share: toplamdaki pay (%)."""
    return (f'<div class="{"top" if top else ""}"><div class="fh-bar"><span style="width:{min(rel, 100):.1f}%"></span></div>'
            f'<div class="fh-bar-lab">Toplamda pay: %{share:.0f}</div></div>')


def val_html(big, small):
    return f'<div class="fh-val">{big}<small>{small}</small></div>'


def preview_html(monthly_kwh, monthly_cost):
    return ('<div class="fh-preview"><div class="label">Bu cihaz evinize eklenirse</div>'
            f'<div class="value">{monthly_kwh:.1f}<small>kWh/ay</small></div>'
            f'<div class="sub">≈ {monthly_cost:.2f} TL/ay</div></div>')


def empty_state_html():
    return (f'<div class="fh-empty"><div class="fh-icon">{svg_icon("plug", 26)}</div><h3>Eviniz henüz boş</h3>'
            "<p>Cihaz ekle sekmesinden cihazlarınızı ekleyin ya da hızlıca denemek için örnek evi yükleyin.</p></div>")


_D = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg>'


def result_html(kwh_diff, cost_diff, percent_change):
    if abs(kwh_diff) < 0.05:
        return ('<div class="fh-result neutral"><div class="headline">Henüz bir değişiklik yok</div>'
                '<div class="detail">Soldaki ayarları değiştirerek senaryonuzu deneyin.</div></div>')
    if kwh_diff < 0:
        return (f'<div class="fh-result good"><div class="headline">{_D % "m6 9 6 6 6-6"}Ayda {-cost_diff:.2f} TL tasarruf</div>'
                f'<div class="detail">Tüketiminiz ayda {-kwh_diff:.1f} kWh (%{-percent_change:.1f}) azalır.</div></div>')
    return (f'<div class="fh-result bad"><div class="headline">{_D % "m18 15-6-6-6 6"}Faturanız ayda {cost_diff:.2f} TL artar</div>'
            f'<div class="detail">Tüketiminiz ayda {kwh_diff:.1f} kWh (%{percent_change:.1f}) artar.</div></div>')


def suggestion_saving_html(cost_saving, kwh_saving, percent_saving):
    """Önerinin aylık tasarrufu (sayılar core/ katmanında hesaplanır)."""
    return (f'<div class="fh-save">−{cost_saving:.2f} TL/ay'
            f'<small>−{kwh_saving:.1f} kWh · %{percent_saving:.0f} daha az</small></div>')
