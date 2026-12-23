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
    "sofa": "M20 9V7a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v2M2 16a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-5a2 2 0 0 0-4 0v2H6v-2a2 2 0 0 0-4 0zM4 18v2M20 18v2",
    "bed": "M2 4v16M2 8h18a2 2 0 0 1 2 2v10M2 17h20M6 8v9",
    "bath": "M9 6 6.500 3.500a1.500 1.500 0 0 0-1-.5C4.700 3 4 3.700 4 4.500V17a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5M2 12h20M7 19v2M17 19v2",
    "leaf": "M11 20A7 7 0 0 1 9.800 6.100C15.500 5 17 4.480 19 2c1 2 2 4.180 2 8 0 5.500-4.780 10-10 10zM2 21c0-3 1.850-5.360 5.080-6C9.500 14.520 12 13 13 12",
    "moon": "M21 12.800A9 9 0 1 1 11.200 3a7 7 0 0 0 9.800 9.800z",
    "clock": "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zM12 6v6l4 2",
    "swap": "M16 3l4 4-4 4M20 7H4M8 21l-4-4 4-4M4 17h16",
    "home": "M3 10.500 12 3l9 7.500V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z",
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
.fh-val{white-space:nowrap;text-align:right;font-weight:700;letter-spacing:-.02em;font-variant-numeric:tabular-nums;line-height:1.25}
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
@media (prefers-reduced-motion:reduce){*,*::before,*::after{transition-duration:.01ms!important;animation:none!important}}
/* v2: çipler, anahtarlar, hızlı erişim kartları, kadran */
.stApp{background:var(--canvas)}
[data-testid="stSidebar"]{background:#12141a}
[data-testid="stSidebar"] .stButton>button{border-radius:999px}
[data-testid="stBaseButton-primary"]{background:var(--lime)!important;color:#2a2000!important;border:0!important}
[data-testid="stBaseButton-primary"]:hover{background:#ffd75e!important}
[data-testid="stPopoverBody"] [data-testid="stBaseButton-primaryFormSubmit"]{background:var(--lime)!important;border:0!important}
[data-testid="stPopoverBody"] [data-testid="stBaseButton-primaryFormSubmit"] p{color:#2a2000!important}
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
[class*="st-key-card"] [data-testid="stSlider"] [role="slider"]{background:#fff;border:3px solid var(--ink)}
[class*="st-key-sug-"]{border-top:1px solid var(--line);padding:8px 4px;border-radius:14px}
[class*="st-key-sug-0"]{border-top:none}

.nw{white-space:nowrap}
/* mobilde cihaz satırı: ad ve çubuk tam satır, değer + anahtar + düzenle aynı satırda */
@media(max-width:640px){
 [class*="st-key-row-"] [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;row-gap:10px!important;column-gap:12px!important}
 [class*="st-key-row-"] [data-testid="stColumn"]{min-width:0!important;width:auto!important}
 [class*="st-key-row-"] [data-testid="stColumn"]:nth-child(1),[class*="st-key-row-"] [data-testid="stColumn"]:nth-child(2){flex:1 1 100%!important}
 [class*="st-key-row-"] [data-testid="stColumn"]:nth-child(3){flex:1 1 auto!important;order:5}
 [class*="st-key-row-"] [data-testid="stColumn"]:nth-child(3) .fh-val{text-align:right}
 [class*="st-key-row-"] [data-testid="stColumn"]:nth-child(4){flex:0 0 auto!important;order:3}
 [class*="st-key-row-"] [data-testid="stColumn"]:nth-child(5){flex:0 0 118px!important;order:4}
}
.fh-room-tag{display:inline-flex;align-items:center;gap:4px;margin-top:4px;padding:1px 8px 1px 6px;border-radius:999px;background:var(--canvas);color:var(--muted);font-size:.74rem;font-weight:600}
.fh-room-tag svg{stroke-width:2}

/* profil sayfası */
.fh-pf{display:flex;align-items:center;gap:20px;background:var(--card);border:1px solid var(--line);border-radius:24px;padding:24px 26px;box-shadow:var(--shadow);margin-bottom:18px}
.fh-pf-av{width:72px;height:72px;border-radius:50%;background:linear-gradient(135deg,#ffc933,#ffe28a);color:var(--ink);display:grid;place-items:center;
 font-size:2rem;font-weight:700;text-transform:uppercase;box-shadow:0 10px 24px -10px rgba(255,201,51,.8)}
.fh-pf-name{font-size:1.8rem;font-weight:800;letter-spacing:-.03em;line-height:1.1}
.fh-pf-meta{color:var(--muted);margin-top:4px}
.fh-home-row{display:flex;justify-content:space-between;align-items:center;gap:12px}
.fh-home-row b{font-weight:600}.fh-home-row span{color:var(--muted);font-size:.85rem}
[class*="st-key-sug-"] p{margin:0}

/* dönem seçici (marka satırının sağında) */
.st-key-top-bar .fh-brand{margin:0}
.st-key-period-wrap{align-items:flex-end}
.st-key-period-wrap [data-testid="stButtonGroup"]{background:#fff;border:1px solid var(--line);border-radius:999px;padding:4px;box-shadow:var(--shadow)}
.fh-bill .big,.fh-mini b,.fh-room-val b,.fh-qrow b,.fh-val{transition:color .2s var(--ease)}

.fh-sub{color:var(--muted);font-weight:500;font-size:.9rem;letter-spacing:0}
/* yazı: başlıklar, marka ve büyük sayılar Comfortaa; gövde Mulish (config.toml) */
.fh-brand span,.fh-bill .big,.fh-mini b,.fh-cell-val b,.fh-dial .mid b,.fh-preview .value,.fh-result .headline,.fh-pf-name,.fh-pf-av,.fh-av,[data-testid="stMetricValue"]{
 font-family:"Comfortaa","Mulish",sans-serif;font-weight:700;letter-spacing:0}
.fh-sr{position:absolute!important;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
/* Streamlit'in markdown altına koyduğu eksi boşluk kendi kartlarımızı kırpmasın */
[data-testid="stMarkdownContainer"]:has(>[class^="fh-"]){margin-bottom:0!important}
.fh-hello{color:var(--muted);font-size:.86rem;margin-top:1px}
.fh-brand div span{display:block;line-height:1.15}

/* sayaç: rakamlar değer değişince döner */
.fh-odo{display:inline-flex;flex-direction:row-reverse;vertical-align:bottom;height:1.15em;overflow:hidden;line-height:1.15}
.fh-odo>span{display:block;height:1.15em}
.fh-odo i{display:block;font-style:normal;text-align:center;width:.62em;transform:translateY(calc(var(--n)*-1.15em));
 transition:transform .9s cubic-bezier(.2,.9,.25,1);transition-delay:var(--w);animation:fhRoll 1.1s cubic-bezier(.2,.9,.25,1) var(--w) backwards}
.fh-odo i b{display:block;height:1.15em;font-weight:inherit;color:inherit}
@keyframes fhRoll{from{transform:translateY(0)}}

/* canlı ev: her oda, tüketimi kadar parlak yanar */
@property --g{syntax:"<number>";initial-value:0;inherits:true}
.fh-scene{--sky:linear-gradient(180deg,#cfe3f7,#eaf1f8 58%,#f7f3e6);--wall:#fff;--room:#fff;--frame:#1b2437;--glow:255,201,51;--glowmax:.62;--txt:#0f172a;--sub:#4b5568;--chip:#eef1f7;--earth:#dfe6d6;
 position:relative;overflow:hidden;border-radius:24px;border:1px solid var(--line);background:var(--sky);box-shadow:var(--shadow);padding:26px 30px 0;margin:2px 0 20px}
.fh-orb{position:absolute;right:34px;top:24px;width:38px;height:38px;border-radius:50%;background:#ffd55c;box-shadow:0 0 0 9px rgba(255,213,92,.25),0 0 46px 12px rgba(255,213,92,.45)}
.fh-roof{position:relative;height:63px;margin:0 -14px -1px;background:var(--frame);clip-path:polygon(50% 0,100% 100%,0 100%)}
.fh-chim{position:absolute;left:22%;top:34px;width:24px;height:46px;background:var(--frame);border-radius:3px 3px 0 0}
.fh-body{position:relative;display:flex;flex-wrap:wrap;gap:6px;background:var(--frame);padding:6px;border-radius:0 0 6px 6px}
.fh-cell{position:relative;overflow:hidden;flex:1 1 var(--b);min-width:0;padding:34px 16px 14px;border-radius:5px;color:var(--txt);transition:--g .9s var(--ease);
 background:radial-gradient(120% 105% at 50% 0,rgba(var(--glow),calc(var(--g)*var(--glowmax))),rgba(var(--glow),calc(var(--g)*.12)) 78%),var(--room)}
.fh-cell::before{content:"";position:absolute;left:50%;top:0;width:2px;height:12px;margin-left:-1px;background:var(--frame);opacity:.7}
.fh-cell::after{content:"";position:absolute;left:50%;top:11px;width:20px;height:10px;margin-left:-10px;border-radius:10px 10px 3px 3px;
 background:color-mix(in srgb,#ffc933 calc(var(--g)*70% + 30%),#8c97ad);box-shadow:0 5px calc(var(--g)*26px) calc(var(--g)*6px) rgba(255,201,51,calc(var(--g)*.9))}
.fh-cell.out::after{background:#8c97ad;box-shadow:none}
.fh-cell-head{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.fh-room-name{font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fh-cell-head span{font-size:.82rem;font-weight:700;color:var(--sub)}
.fh-cell-val{margin-top:2px;white-space:nowrap}
.fh-cell-val b{font-size:1.55rem}
.fh-cell-val small,.fh-cell-cost{color:var(--sub);font-size:.82rem}
.fh-cell-val small{margin-left:5px}
.fh-cell-devs{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.fh-cell-devs span{width:30px;height:30px;border-radius:9px;display:grid;place-items:center;background:var(--frame);color:#ffc933;transition:background .4s var(--ease),color .4s var(--ease),transform .2s var(--ease)}
.fh-cell-devs span:hover{transform:translateY(-2px)}
.fh-cell-devs span.off{background:transparent;color:var(--sub);box-shadow:inset 0 0 0 1px currentColor;opacity:.5}
.fh-ground{position:relative;display:flex;align-items:center;gap:12px;margin:0 -30px;padding:13px 30px;background:var(--earth);color:var(--txt);font-size:.85rem}
.fh-ground b{font-weight:700;white-space:nowrap}
.fh-ground span{white-space:nowrap}
.fh-flow{flex:1;min-width:24px;height:4px;border-radius:4px;background:repeating-linear-gradient(90deg,#e0a400 0 10px,transparent 10px 22px);animation:fhFlow var(--s) linear infinite}
.fh-flow.idle{animation:none;opacity:.3}
@keyframes fhFlow{to{background-position:22px 0}}
.fh-scene-note{color:var(--muted);font-size:.85rem;margin:-8px 0 18px}
@media(max-width:640px){.fh-scene{padding:22px 16px 0}.fh-roof{margin:0 -8px -1px}.fh-cell{flex-basis:40%;padding:32px 12px 12px}.fh-ground{margin:0 -16px;padding:12px 16px}.fh-orb{right:18px;top:16px;width:28px;height:28px}}

/* sekmeler: seçim göstergesi kayan bir hap */
.stTabs [role="tablist"]{width:fit-content;max-width:100%;gap:2px;padding:4px;border:1px solid var(--line)!important;border-radius:999px;background:var(--card);box-shadow:var(--shadow)}
.stTabs [role="tab"]{position:relative;isolation:isolate;padding:9px 18px!important;border-radius:999px}
.stTabs [role="tab"][aria-selected="true"] p{color:#fff}
.stTabs .react-aria-SelectionIndicator{position:absolute;inset:0;height:100%!important;width:100%;border-radius:999px;background:var(--ink)!important;z-index:-1;transition:translate .35s var(--ease),width .35s var(--ease)}
[data-testid="stTabPanel"]{animation:fhIn .35s var(--ease)}
@keyframes fhIn{from{opacity:0;transform:translateY(6px)}}

.stTabs [role="tablist"]::before,.stTabs [role="tablist"]::after{display:none!important}

/* hizalama */
.st-key-card-devices{gap:4px}
[class*="st-key-sug-"] [data-testid="stMarkdownContainer"]{margin-bottom:0!important}
[data-testid="stCaptionContainer"]{opacity:1!important;color:var(--muted)}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"]{color:#9aa4b8}
[data-testid="stSidebar"] .fh-members{margin-bottom:0}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(>.fh-side-lab:only-child){margin-bottom:-14px!important}

/* karbon ayak izi */
.fh-co2{display:flex;align-items:center;gap:20px;flex-wrap:wrap;padding:22px 24px;border-radius:20px;color:#eafaf1;background:radial-gradient(60% 140% at 100% 0,rgba(134,239,172,.28),transparent 70%),linear-gradient(120deg,#0b3b2a,#0f5a3e)}
.fh-co2 .ic{display:grid;place-items:center;width:58px;height:58px;border-radius:18px;background:rgba(255,255,255,.12);color:#a7f3c5}
.fh-co2 b{display:block;font-family:"Comfortaa","Mulish",sans-serif;font-weight:700;line-height:1.15;white-space:nowrap}
.fh-co2 .main b{font-size:2.1rem}.fh-co2 .main small{font-size:1rem;margin-left:8px;color:#a7f3c5}
.fh-co2 span{color:#bfe5d1;font-size:.86rem}
.fh-co2 .side{display:flex;gap:28px;margin-left:auto}.fh-co2 .side b{font-size:1.25rem}
@media(max-width:640px){.fh-co2 .side{margin-left:0}.fh-co2 .main b{font-size:1.7rem}}

/* ev halkı sayfası */
.fh-hh-stats{display:flex;flex-wrap:wrap;gap:12px 40px;margin-left:auto}
.fh-hh-stats b{display:block;font-family:"Comfortaa","Mulish",sans-serif;font-size:1.35rem;font-weight:700;white-space:nowrap}
.fh-hh-stats span{color:var(--muted);font-size:.84rem}
.fh-hh{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:14px;margin-top:4px}
.fh-person{display:flex;align-items:center;gap:14px;padding:16px;border:1px solid var(--line);border-radius:18px;min-width:0}
.fh-person.me{border-color:var(--lime);box-shadow:inset 0 0 0 1px var(--lime)}
.fh-person>i{flex:none;width:48px;height:48px;border-radius:50%;display:grid;place-items:center;font-style:normal;font-weight:800;font-size:1.15rem;text-transform:uppercase;color:#0f172a}
.fh-person div{min-width:0}
.fh-person b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.fh-person span{display:block;color:var(--muted);font-size:.85rem;line-height:1.4}
.st-key-card-invite [data-testid="stCode"] pre{background:rgba(255,201,51,.14)!important;border:1px dashed #d9a514}
.st-key-card-invite [data-testid="stCode"] code{font-size:1.15rem;font-weight:700;letter-spacing:.2em;color:#7a5600!important}
@media(max-width:640px){.fh-pf{flex-wrap:wrap}.fh-hh-stats{margin-left:0}}

/* öneriler: bütçe merdiveni */
.fh-goal{display:flex;flex-wrap:wrap;gap:6px 28px;align-items:baseline;margin:2px 0 14px}
.fh-goal b{font-family:"Comfortaa","Mulish",sans-serif;font-size:1.7rem;font-weight:700}
.fh-goal span{color:var(--muted);font-size:.88rem;margin-left:6px}
.fh-goal .ok{color:var(--green);font-weight:700}.fh-goal .no{color:var(--red);font-weight:700}
.fh-stairs{display:grid;gap:10px}
.fh-stair-top{display:flex;justify-content:space-between;gap:12px;font-size:.92rem;margin-bottom:5px}
.fh-stair-top span:first-child{font-weight:600}
.fh-stair-top em{font-style:normal;white-space:nowrap;color:var(--muted);font-variant-numeric:tabular-nums}
.fh-stair-top em b{color:var(--green)}
.fh-stair-bar{position:relative;height:14px;border-radius:999px;background:var(--canvas)}
.fh-stair-bar .left{position:absolute;inset:0 auto 0 0;border-radius:999px;background:var(--ink);transition:width .8s var(--ease)}
.fh-stair-bar .gone{position:absolute;top:0;bottom:0;border-radius:0 999px 999px 0;opacity:.75;background:repeating-linear-gradient(135deg,var(--green) 0 4px,transparent 4px 8px)}
.fh-stair-bar .goal{position:absolute;top:-4px;bottom:-4px;width:3px;margin-left:-1.5px;border-radius:3px;background:var(--lime);box-shadow:0 0 0 2px var(--card)}
.fh-stair.done .left{background:var(--green)}
.fh-stair-key{color:var(--muted);font-size:.82rem;margin-top:10px}
.fh-stair-key i{display:inline-block;width:3px;height:12px;border-radius:3px;background:var(--lime);vertical-align:-2px;margin-right:6px}

/* öneri satırları */
.fh-adv{display:flex;gap:14px;align-items:center}
.fh-adv p{margin:2px 0 0;color:var(--muted);font-size:.86rem;line-height:1.4}
.fh-pay{display:inline-block;margin-top:6px;padding:2px 10px;border-radius:999px;font-size:.78rem;font-weight:700;background:var(--green-soft);color:var(--green)}
.fh-pay.mid{background:rgba(255,201,51,.22);color:var(--pay-mid,#7a5600)}.fh-pay.long{background:var(--red-soft);color:var(--red)}
.fh-group{color:var(--muted);font-size:.88rem;margin:10px 0 2px}

/* 24 saatlik tarife şeridi */
.fh-day{position:relative;display:flex;height:46px;border-radius:14px;margin:26px 0 22px}
.fh-day>div{display:grid;place-content:center;text-align:center;font-size:.8rem;font-weight:700;line-height:1.2;white-space:nowrap;min-width:0;overflow:hidden}
.fh-day>div:first-child{border-radius:14px 0 0 14px}.fh-day>div:nth-child(4){border-radius:0 14px 14px 0}
.fh-day .night{background:#1b2a55;color:#dbe4ff}.fh-day .day{background:#ffe9a8;color:#4a3600}.fh-day .peak{background:#e2574c;color:#fff}
.fh-day .now{position:absolute;overflow:visible;top:-8px;bottom:-8px;width:3px;margin-left:-1.5px;border-radius:3px;background:var(--now,var(--ink));box-shadow:0 0 0 2px var(--card)}
.fh-day .now::before{content:"şu an";position:absolute;bottom:100%;left:50%;transform:translateX(-50%);font-size:.72rem;color:var(--muted)}
.fh-hours{position:relative;height:16px;margin-top:-18px;font-size:.74rem;color:var(--muted)}
.fh-hours span{position:absolute;transform:translateX(-50%)}

@media(max-width:640px){
 .stTabs [role="tab"]{padding:9px 13px!important}
 .stTabs [role="tab"] p span{display:none}
 [class*="st-key-sug-"] [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:8px 12px!important}
 [class*="st-key-sug-"] [data-testid="stColumn"]{min-width:0!important;width:auto!important;flex:1 1 40%!important}
 [class*="st-key-sug-"] [data-testid="stColumn"]:first-child{flex-basis:100%!important}
 .fh-goal .ok,.fh-goal .no{margin-left:0}
}

/* yumuşak geçişler */
.fh-bar span,.fh-strip span{transition:width .8s var(--ease),opacity .15s var(--ease)}
[class*="st-key-qa-"]{height:100%;transition:transform .25s var(--ease),box-shadow .25s var(--ease)}
[class*="st-key-qa-"]:hover{transform:translateY(-3px);box-shadow:0 16px 30px -18px rgba(15,23,42,.4)}
[class*="st-key-qa-"] .fh-name{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
[data-testid="stBaseButton-primary"]:hover,[data-testid="stBaseButton-primaryFormSubmit"]:hover{box-shadow:0 10px 24px -10px rgba(255,201,51,.9)}
.fh-dial .track{stroke:#e7e9ee}.fh-dial .knob{fill:#fff;stroke:#12141a}
.fh-dial .tick{stroke:#cfd3dc;transition:stroke .3s}.fh-dial .tick.on{stroke:#ffc933}
.fh-dial .val{transition:stroke-dasharray .6s var(--ease)}
.fh-dial .turn{transform-origin:150px 150px;transition:transform .6s var(--ease)}

/* anahtarlar */
[data-testid="stCheckbox"] label:has(input:checked)>div:first-of-type{background:var(--lime)!important}
[data-testid="stCheckbox"] label:has(input:checked)>div:first-of-type>div{background:#fff!important}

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

@media(max-width:700px){.fh-mini{display:grid;grid-template-columns:repeat(2,1fr);width:100%}.fh-mini div{min-width:0;padding:10px 12px}}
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


# Dönem -> (sıfat, birim): "Tahmini aylık fatura", "kWh / ay"
PERIOD_WORDS = {"Günlük": ("günlük", "gün"), "Haftalık": ("haftalık", "hafta"),
                "Aylık": ("aylık", "ay"), "Yıllık": ("yıllık", "yıl")}

# Oda adında geçen kelimeye göre simge
ROOM_ICONS = [("salon", "sofa"), ("oturma", "sofa"), ("mutfak", "utensils"), ("yatak", "bed"),
              ("çocuk", "bed"), ("banyo", "bath"), ("çalışma", "laptop"), ("ofis", "laptop")]

# Yeni cihaz eklerken önerilen oda (adında geçen kelimeye göre); kullanıcı değiştirebilir
_ROOM_RULES = [("buzdolab", "Mutfak"), ("fırın", "Mutfak"), ("mikrodalga", "Mutfak"), ("kettle", "Mutfak"),
               ("bulaşık", "Mutfak"), ("çamaşır", "Banyo"), ("kurutma", "Banyo"), ("saç", "Banyo"),
               ("şofben", "Banyo"), ("bilgisayar", "Çalışma odası"), ("modem", "Çalışma odası")]


def room_icon(room, size=22):
    lowered = room.lower()
    return svg_icon(next((k for w, k in ROOM_ICONS if w in lowered), "home"), size)


def default_room(device_name):
    lowered = device_name.lower()
    return next((room for word, room in _ROOM_RULES if word in lowered), "Salon")


def fmt_num(value):
    """Sayı büyüdükçe ondalığı azaltır: 4.25 / 28.4 / 128 / 1 534"""
    if value >= 100:
        return f"{value:,.0f}".replace(",", " ")
    return f"{value:.1f}" if value >= 10 else f"{value:.2f}"


def fmt_money(value):
    """TL tutarı: 18.00 / 1 534"""
    return f"{value:,.0f}".replace(",", " ") if value >= 1000 else f"{value:.2f}"


def fmt_price(value):
    """Kuruşsuz tutar (cihaz fiyatı, hedef): 100 / 35 000"""
    return f"{value:,.0f}".replace(",", " ")


def odometer_html(text):
    """Rakamları dönerek değişen sayı. Ekran okuyucu düz metni okur."""
    strip = "".join(f"<b>{d}</b>" for d in range(10))
    cells = []
    for i, ch in enumerate(reversed(text)):  # birler basamağı hep ilk sırada: değer uzayınca kaymaz
        cells.append(f'<span><i style="--n:{ch};--w:{i * 40}ms">{strip}</i></span>' if ch.isdigit()
                     else f"<span>{'&nbsp;' if ch == ' ' else escape(ch)}</span>")
    return f'<span class="fh-sr">{escape(text)}</span><span class="fh-odo" aria-hidden="true">{"".join(cells)}</span>'


def house_scene_html(rooms, unit, daily_kwh):
    """Evin kesiti: odalar tüketimleri kadar parlak yanar. rooms: core.calculator.room_lights çıktısı."""
    basis = "34%" if len(rooms) in (2, 4) else "26%"  # 4 oda 2+2, diğerleri satırda en çok 3
    cells = []
    for r in rooms:
        out = not any(on for _, on in r["devices"])
        glow = 0 if out else 0.12 + 0.88 * r["light"]
        icons = "".join(
            f'<span class="{"on" if on else "off"}" role="img" title="{escape(n)}{"" if on else " (kapalı)"}" '
            f'aria-label="{escape(n)}{"" if on else " (kapalı)"}">{device_icon(n, 17)}</span>' for n, on in r["devices"])
        cells.append(
            f'<div class="fh-cell{" out" if out else ""}" style="--g:{glow:.2f};--b:{basis};flex-grow:{1 + r["light"]:.2f}">'
            f'<div class="fh-cell-head"><div class="fh-room-name">{escape(r["room"])}</div>'
            f'<span>%{r["share_percent"]:.0f}</span></div>'
            f'<div class="fh-cell-val"><b>{fmt_num(r["kwh"]) if r["kwh"] else "0"}</b><small>kWh/{unit}</small></div>'
            f'<div class="fh-cell-cost">{fmt_money(r["cost"])} TL/{unit}</div>'
            f'<div class="fh-cell-devs">{icons}</div></div>')
    speed = min(3.0, max(0.35, 8 / daily_kwh)) if daily_kwh else 0
    flow = f'<div class="fh-flow" style="--s:{speed:.2f}s"></div>' if speed else '<div class="fh-flow idle"></div>'
    return ('<div class="fh-scene"><div class="fh-orb"></div><div class="fh-chim"></div><div class="fh-roof"></div>'
            f'<div class="fh-body">{"".join(cells)}</div>'
            f'<div class="fh-ground"><span>Şebeke</span>{flow}<b>{fmt_num(daily_kwh) if daily_kwh else "0"} kWh/gün</b></div></div>'
            '<div class="fh-scene-note">Oda ne kadar parlaksa o kadar çok tüketiyor. '
            'Aşağıdan bir cihazı kapatın, ışığı değişsin.</div>')


def greeting(hour):
    """Saate göre selamlama."""
    if 5 <= hour < 12:
        return "Günaydın"
    if 12 <= hour < 18:
        return "İyi günler"
    return "İyi akşamlar" if 18 <= hour < 23 else "İyi geceler"


def qcard_html(name, power_w, hours, kwh, share, unit="ay"):
    return (f'<div class="fh-tile">{device_icon(name, 40)}</div>'
            f'<div class="fh-name">{escape(name)}</div>'
            f'<div class="fh-meta">{power_w:g} W · {hours:g} saat/gün</div>'
            f'<div class="fh-qrow"><b>{fmt_num(kwh)}<small>kWh/{unit}</small></b><span>%{share:.0f}</span></div>')


def gauge_html(hours, current, name):
    """Kadran görünümü (yalnızca gösterim); değeri altındaki kaydırıcı belirler."""
    import math
    cx = cy = 150
    r, a0, sweep = 108, 135, 270
    pt = lambda a, rad: (cx + rad * math.cos(math.radians(a)), cy + rad * math.sin(math.radians(a)))
    ang = a0 + hours / 24 * sweep
    x1, y1 = pt(a0, r)
    xe, ye = pt(a0 + sweep, r)
    arc = f"M{x1:.1f} {y1:.1f}A{r} {r} 0 1 1 {xe:.1f} {ye:.1f}"
    ticks = ""
    for i in range(49):
        a = a0 + i / 48 * sweep
        p1, p2 = pt(a, 128), pt(a, 144 if i % 6 == 0 else 138)
        ticks += (f'<line class="tick{" on" if a <= ang + 0.01 else ""}" x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" '
                  f'x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke-width="{3 if i % 6 == 0 else 2}" stroke-linecap="round"/>')
    shown = f"{hours:g}"
    return ('<div class="fh-dial" role="img" aria-label="' + escape(f"{name}: günde {shown} saat") + '">'
            f'<svg viewBox="0 0 300 300" aria-hidden="true">{ticks}'
            f'<path class="track" d="{arc}" fill="none" stroke-width="10" stroke-linecap="round"/>'
            f'<path class="val" d="{arc}" pathLength="100" fill="none" stroke="#ffc933" stroke-width="10" '
            f'stroke-linecap="round" style="stroke-dasharray:{hours / 24 * 100:.2f} 200"/>'
            f'<g class="turn" style="transform:rotate({ang - a0:.2f}deg)">'
            f'<circle class="knob" cx="{x1:.1f}" cy="{y1:.1f}" r="13" stroke-width="3"/></g></svg>'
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
.fh-form-head p{color:var(--muted);margin:0 0 4px}
.st-key-card-login [data-testid="stFormSubmitButton"] button{height:48px;font-weight:700;transition:transform .15s var(--ease),box-shadow .15s var(--ease)}
.st-key-card-login [data-testid="stFormSubmitButton"] button:hover{transform:translateY(-1px);box-shadow:0 12px 26px -10px rgba(15,23,42,.7)}
.fh-or{display:flex;align-items:center;gap:12px;color:var(--muted);font-size:.8rem;margin:0}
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


def profile_head_html(username, since, home_count):
    """Profil sayfasının üst kartı."""
    return (f'<div class="fh-pf"><div class="fh-pf-av">{escape(username[:1])}</div><div>'
            f'<div class="fh-pf-name">{escape(username)}</div>'
            f'<div class="fh-pf-meta">{escape(since)} tarihinden beri üye · {home_count} ev</div></div></div>')


DARK_CSS = """
<style>
/* koyu tema: açık temanın renklerini koyu tonlarla değiştirir */
:root{--card:#121a2b;--line:#232d45;--muted:#97a3bb;--canvas:#0a0f1c;--green:#4ade80;--green-soft:rgba(34,197,94,.13);--red-soft:rgba(248,113,113,.13);
 --shadow:0 1px 2px rgba(0,0,0,.35),0 12px 30px rgba(0,0,0,.35)}
.stApp{background:radial-gradient(1000px 520px at 95% -10%,rgba(255,201,51,.08),transparent 60%),radial-gradient(800px 500px at -10% 110%,rgba(79,70,229,.10),transparent 60%),var(--canvas)!important}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3,[data-testid="stMain"] h4,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] p,[data-testid="stMain"] [data-testid="stMarkdownContainer"] li,[data-testid="stMain"] [data-testid="stWidgetLabel"] p,
[data-testid="stMain"] label,.fh-name,.fh-room-name,.fh-val,.fh-qrow b,.fh-dial .mid b,.fh-room-val b,.fh-brand span,.fh-pf-name,.fh-rows-head h4{color:#eef1f7}
[data-testid="stMain"] [data-testid="stCaptionContainer"],[data-testid="stMain"] [data-testid="stCaptionContainer"] p{color:var(--muted)!important}
.fh-brand b{background:var(--lime);color:var(--ink)}
.fh-bill{background:linear-gradient(160deg,#151f38,#0f1629);border:1px solid #26314d}
/* giriş alanları, açılır listeler, menüler */
[data-testid="stMain"] [data-baseweb="input"],[data-testid="stMain"] [data-baseweb="input"]>div,[data-testid="stMain"] [data-baseweb="base-input"],
[data-testid="stMain"] [data-baseweb="select"]>div,[data-testid="stMain"] input,[data-testid="stMain"] textarea,
[data-testid="stPopoverBody"] [data-baseweb="input"],[data-testid="stPopoverBody"] [data-baseweb="base-input"],[data-testid="stPopoverBody"] [data-baseweb="select"]>div,[data-testid="stPopoverBody"] input{
 background:#18213a!important;color:#eef1f7!important;border-color:#2a3553!important}
[data-testid="stMain"] [data-baseweb="input"],[data-testid="stMain"] [data-baseweb="select"]>div,[data-testid="stTextInputRootElement"],
[data-testid="stNumberInputContainer"],[data-testid="stPopoverBody"] [data-baseweb="input"],[data-testid="stPopoverBody"] [data-baseweb="select"]>div{border-color:#2a3553!important}
[data-testid="stMain"] [data-baseweb="select"] div,[data-testid="stPopoverBody"] [data-baseweb="select"] div{background-color:transparent!important;color:#eef1f7}
[data-testid="stMain"] [data-baseweb="select"]>div,[data-testid="stPopoverBody"] [data-baseweb="select"]>div{background-color:#18213a!important}
[data-baseweb="input"] button,[data-baseweb="base-input"]~div,[data-baseweb="base-input"]~div button{background:#18213a!important;color:#cbd3e1!important}
[data-testid="stMain"] input::placeholder,[data-testid="stPopoverBody"] input::placeholder{color:#6f7b93!important}
[data-testid="stMain"] [data-baseweb="select"] svg,[data-testid="stPopoverBody"] [data-baseweb="select"] svg{color:#cbd3e1}
[data-testid="stNumberInputContainer"] button{background:#18213a!important;color:#cbd3e1!important}
[data-baseweb="popover"] [role="listbox"],[data-baseweb="popover"] ul,[data-baseweb="menu"]{background:#18213a!important}
[data-baseweb="popover"] li{color:#e6eaf2!important}
[data-baseweb="popover"] li[aria-selected="true"],[data-baseweb="popover"] li:hover{background:#222d4a!important}
[data-testid="stPopoverBody"]{background:#121a2b!important;border:1px solid #26314d!important;color:#e6eaf2}
[data-testid="stPopoverBody"] p,[data-testid="stPopoverBody"] label{color:#e6eaf2}
/* düğmeler */
[data-testid="stMain"] [data-testid="stBaseButton-secondary"],[data-testid="stMain"] [data-testid="stPopover"] button,
[data-testid="stPopoverBody"] [data-testid="stBaseButton-secondary"],[data-testid="stMain"] [data-testid="stBaseButton-secondaryFormSubmit"]{
 background:#18213a!important;color:#e6eaf2!important;border:1px solid #2a3553!important}
[data-testid="stMain"] [data-testid="stBaseButton-secondary"]:hover,[data-testid="stMain"] [data-testid="stPopover"] button:hover{background:#202b47!important}
[data-testid="stMain"] [data-testid="stBaseButton-secondary"] p,[data-testid="stMain"] [data-testid="stPopover"] button p{color:#e6eaf2!important}
[data-testid="stBaseButton-primaryFormSubmit"]{background:var(--lime)!important;color:#2a2000!important;border:0!important}
[data-testid="stBaseButton-primaryFormSubmit"] p,[data-testid="stBaseButton-primary"] p{color:#2a2000!important}
[data-testid="stMetricDelta"]{background:#222c46!important;color:#cbd3e1!important}
[data-testid="stMetricDelta"] svg{fill:#cbd3e1}
.fh-home-row b{color:#eef1f7}
[data-testid="stButtonGroup"] button{background:#18213a!important;box-shadow:none}
[data-testid="stButtonGroup"] button p{color:#cbd3e1!important}
[data-testid="stButtonGroup"] button[aria-checked="true"],[data-testid="stButtonGroup"] button[aria-pressed="true"],
[data-testid="stButtonGroup"] button[data-testid="stBaseButton-pillsActive"],[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"]{background:var(--lime)!important}
[data-testid="stButtonGroup"] button[aria-checked="true"] p,[data-testid="stButtonGroup"] button[aria-pressed="true"] p,
[data-testid="stButtonGroup"] button[data-testid="stBaseButton-pillsActive"] p,[data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"] p{color:#1c1600!important}
.st-key-period-wrap [data-testid="stButtonGroup"]{background:#121a2b;border-color:#26314d}
/* sekmeler, anahtarlar */
.stTabs [role="tablist"]{border-color:var(--line)}
.stTabs [role="tab"] p{color:var(--muted)}
.stTabs [role="tab"][aria-selected="true"] p{color:#fff}
.stTabs [data-baseweb="tab-highlight"]{background:var(--lime)}
[data-testid="stMain"] [data-testid="stCheckbox"] label:not(:has(input:checked))>div:first-of-type{background:#2a3553!important}
/* kartlar ve satırlar */
[class*="st-key-row-"]:hover{background:#18213a}
.fh-icon{background:#1b2540;color:#e6eaf2}
.top .fh-icon,[class*="st-key-qa-0"] .fh-tile{background:rgba(255,201,51,.16);color:var(--lime)}
[class*="st-key-qa-"]{background:var(--card);border-color:var(--line)}
[class*="st-key-qa-"]:hover{background:#18213a}
.fh-tile{background:#1b2540;color:#e6eaf2}
.fh-bar{background:#222c46}.fh-bar span{background:#cbd5e1}.top .fh-bar span{background:var(--lime)}
.fh-preview{background:#18213a;border:1px solid #2a3553}
.fh-empty .fh-icon{background:var(--lime);color:var(--ink)}
.fh-result.good{color:#4ade80}.fh-result.bad{color:#f87171}.fh-result.neutral{background:#18213a;color:#cbd3e1}
[data-testid="stMetric"]{background:#18213a}
[data-testid="stTextInputRootElement"],[data-testid="stTextInputRootElement"] div,[data-testid="stTextInputRootElement"] button{background-color:#18213a!important;color:#cbd3e1!important}
[data-testid="stSliderTickBar"] p,[data-testid="stSliderThumbValue"] p{color:#cbd3e1!important}
[data-testid="stSlider"] [role="group"]>div>div:first-child{filter:invert(1) hue-rotate(180deg)}
[data-testid="stSlider"] [role="group"]>div>div:nth-child(2){background:var(--lime)!important;border-color:var(--lime)!important}
[data-testid="stSelectbox"] div:has(input):not(:has([data-testid="stWidgetLabel"])){background-color:#18213a!important;border-color:#2a3553!important;border-radius:.7rem;color:#eef1f7}
[data-testid="stSelectbox"] svg{color:#cbd3e1;fill:currentColor}
[data-testid="stAlert"] [data-testid="stAlertContainer"]{background:#18213a!important;color:#e6eaf2!important;border-left:4px solid #60a5fa}
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]){border-left-color:#f87171}
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]){border-left-color:#fbbf24}
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]){border-left-color:#4ade80}
.fh-pf{background:var(--card);border-color:var(--line)}
/* öneriler */
.fh-person b,.fh-hh-stats b{color:#eef1f7}
.st-key-card-invite [data-testid="stCode"] code{color:#ffd75e!important}
[data-testid="stMain"] .fh-adv p{color:var(--muted)}
.fh-goal b,.fh-stair-top span:first-child{color:#eef1f7}
[data-testid="stNumberInputContainer"],[data-testid="stNumberInputContainer"] div{background-color:#18213a!important;border-color:#2a3553!important}
:root{--red:#f87171;--pay-mid:#ffd75e;--now:#fff}
.fh-stair-bar{background:#222c46}.fh-stair .left{background:#cbd5e1}.fh-stair.done .left{background:var(--green)}
/* canlı ev: gece */
.fh-scene{--sky:radial-gradient(2.5px 2.5px at 12% 22%,#fff,transparent),radial-gradient(2px 2px at 27% 9%,#cbd5e1,transparent),radial-gradient(2.5px 2.5px at 38% 16%,#fff,transparent),radial-gradient(2px 2px at 66% 8%,#fff,transparent),radial-gradient(2.5px 2.5px at 79% 20%,#cbd5e1,transparent),radial-gradient(2px 2px at 5% 48%,#fff,transparent),linear-gradient(180deg,#0b1430,#18224a);
 --room:#111a30;--frame:#33405f;--glowmax:.5;--txt:#f4f6fb;--sub:#c3cbdc;--earth:#0e1626}
.fh-orb{background:#f1f4fb;box-shadow:0 0 36px 6px rgba(220,230,255,.35)}
.fh-cell-devs span.on{background:rgba(8,13,26,.65)}
.fh-dial .track{stroke:#26314d}.fh-dial .tick{stroke:#3a4766}
.stTabs [role="tab"][aria-selected="true"] p,.stTabs [role="tab"][aria-selected="true"] span{color:#1c1600!important}
.stTabs .react-aria-SelectionIndicator{background:var(--lime)!important}
</style>
"""


def brand_html(hello=""):
    """Marka satırı; hello verilirse altına selamlama yazar."""
    sub = f'<div class="fh-hello">{escape(hello)}</div>' if hello else ""
    return f'<div class="fh-brand"><b>{svg_icon("zap", 20)}</b><div><span>Future Home</span>{sub}</div></div>'


def hero_html(bill, minis, shares, say, period="Aylık"):
    """Üst bant: fatura, özet kutuları, tüketim şeridi.

    minis: [(değer, etiket)]. shares: [(ad, pay %)] büyükten küçüğe.
    say: tek cümlelik açıklama (HTML kabul eder). period: PERIOD_WORDS anahtarı.
    """
    adj = PERIOD_WORDS[period][0]
    mini = "".join(f"<div><b>{v}</b><span>{l}</span></div>" for v, l in minis)
    strip = legend = ""
    if shares:
        strip = '<div class="fh-strip" role="img" aria-label="Tüketimin cihazlara dağılımı">' + "".join(
            f'<span style="width:{max(p, .6):.2f}%;{rank_style(i, len(shares))}" title="{escape(n)}: %{p:.0f}"></span>'
            for i, (n, p) in enumerate(shares)) + "</div>"
        legend = '<div class="fh-legend">' + "".join(
            f'<span><i style="{rank_style(i, len(shares))}"></i>{escape(n)} %{p:.0f}</span>'
            for i, (n, p) in enumerate(shares[:4])) + (
            f"<span>+{len(shares) - 4} cihaz</span>" if len(shares) > 4 else "") + "</div>"
    return ('<div class="fh-bill"><div class="fh-bill-top"><div>'
            f'<div class="lab">Tahmini {adj} fatura</div><div class="big">{odometer_html(bill)}<small>TL</small></div>'
            f'<div class="say">{say}</div></div><div class="fh-mini">{mini}</div></div>{strip}{legend}</div>')


def tip_html(title, text):
    return (f'<div class="fh-tip"><div class="ic">{svg_icon("bulb", 22)}</div>'
            f'<div><b>{escape(title)}</b><span>{escape(text)}</span></div></div>')


def row_name_html(name, power_w, hours, top=False, days=7, room=None):
    parts = [f"{power_w:g} W", f"{hours:g} saat/gün"] + ([f"haftada {days:g} gün"] if days < 7 else [])
    meta = " · ".join(f'<span class="nw">{p}</span>' for p in parts)
    room_html = f'<div class="fh-room-tag">{room_icon(room, 12)}{escape(room)}</div>' if room else ""
    return (f'<div class="fh-who {"top" if top else ""}"><div class="fh-icon">{device_icon(name)}</div>'
            f'<div><div class="fh-name">{escape(name)}</div>'
            f'<div class="fh-meta">{meta}</div>{room_html}</div></div>')


def row_bar_html(share, rel, top=False):
    """rel: en büyük cihaza göre uzunluk (0-100); share: toplamdaki pay (%)."""
    return (f'<div class="{"top" if top else ""}"><div class="fh-bar"><span style="width:{min(rel, 100):.1f}%"></span></div>'
            f'<div class="fh-bar-lab">Payı %{share:.0f}</div></div>')


def val_html(big, small):
    return f'<div class="fh-val">{big}<small>{small}</small></div>'


def preview_html(kwh, cost, unit="ay"):
    return ('<div class="fh-preview"><div class="label">Bu cihaz evinize eklenirse</div>'
            f'<div class="value">{fmt_num(kwh)}<small>kWh/{unit}</small></div>'
            f'<div class="sub">≈ {fmt_money(cost)} TL/{unit}</div></div>')


def empty_state_html():
    return (f'<div class="fh-empty"><div class="fh-icon">{svg_icon("plug", 26)}</div><h3>Eviniz henüz boş</h3>'
            "<p>Cihaz ekle sekmesinden cihazlarınızı ekleyin ya da hızlıca denemek için örnek evi yükleyin.</p></div>")


_D = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg>'


def carbon_html(kg, unit, yearly_kg, top_name, top_share):
    """Karbon ayak izi kartı. kg: seçili dönem; yearly_kg: yıllık."""
    return (f'<div class="fh-co2"><div class="ic">{svg_icon("leaf", 30)}</div><div class="main"><b>{fmt_num(kg)}'
            f'<small>kg CO₂/{unit}</small></b><span>Elektrik tüketiminizin karbon ayak izi</span></div>'
            f'<div class="side"><div><b>{fmt_price(yearly_kg)} kg</b><span>yılda</span></div>'
            f'<div><b>%{top_share:.0f}</b><span>{escape(top_name)}</span></div></div></div>')


def co2_note(kwh, co2):
    """Önerinin alt satırı: 36.0 kWh · 16.9 kg CO₂ az"""
    return f"{kwh:.1f} kWh, {co2:.1f} kg CO₂ az"


def result_html(kwh_diff, cost_diff, percent_change, co2_diff):
    if abs(kwh_diff) < 0.05:
        return ('<div class="fh-result neutral"><div class="headline">Henüz bir değişiklik yok</div>'
                '<div class="detail">Soldaki ayarları değiştirerek senaryonuzu deneyin.</div></div>')
    if kwh_diff < 0:
        return (f'<div class="fh-result good"><div class="headline">{_D % "m6 9 6 6 6-6"}Ayda {-cost_diff:.2f} TL tasarruf</div>'
                f'<div class="detail">Tüketiminiz ayda {-kwh_diff:.1f} kWh (%{-percent_change:.1f}), karbon ayak iziniz {-co2_diff:.1f} kg azalır.</div></div>')
    return (f'<div class="fh-result bad"><div class="headline">{_D % "m18 15-6-6-6 6"}Faturanız ayda {cost_diff:.2f} TL artar</div>'
            f'<div class="detail">Tüketiminiz ayda {kwh_diff:.1f} kWh (%{percent_change:.1f}), karbon ayak iziniz {co2_diff:.1f} kg artar.</div></div>')


# --- Ev halkı ----------------------------------------------------------------
_PERSON_COLORS = ["#ffc933", "#a7d8c9", "#b9c4f5", "#f5b8a8", "#cfe08a"]


def household_head_html(home_name, count, stats):
    """Ev halkı sayfasının başlığı. stats: [(değer, etiket)]"""
    boxes = "".join(f"<div><b>{escape(v)}</b><span>{escape(label)}</span></div>" for v, label in stats)
    return (f'<div class="fh-pf"><div class="fh-pf-av">{escape(home_name[:1])}</div><div>'
            f'<div class="fh-pf-name">{escape(home_name)}</div><div class="fh-pf-meta">{count} kişi</div></div>'
            f'<div class="fh-hh-stats">{boxes}</div></div>')


def household_html(people):
    """Üye kartları. people: [(ad, rol, katılma metni, kendisi mi)]"""
    cards = "".join(
        f'<div class="fh-person{" me" if me else ""}"><i style="background:{_PERSON_COLORS[i % len(_PERSON_COLORS)]}">'
        f'{escape(name[:1])}</i><div><b title="{escape(name)}">{escape(name)}</b>'
        f'<span>{escape(role)}{" · siz" if me else ""}</span>{f"<span>{escape(since)}</span>" if since else ""}</div></div>'
        for i, (name, role, since, me) in enumerate(people))
    return f'<div class="fh-hh">{cards}</div>'


# --- Akıllı öneriler (sayılar core/advice.py'den gelir) ----------------------
def budget_html(plan):
    """Bütçe merdiveni: her adımdan sonra kalan fatura ve hedef çizgisi. plan: core.advice.BudgetPlan"""
    full = max(plan.current_cost, plan.target) or 1
    goal = f'<div class="goal" style="left:{plan.target / full * 100:.1f}%"></div>'

    def stair(title, note, cost, gone=0.0, done=False):
        left = cost / full * 100
        gone_html = f'<div class="gone" style="left:{left:.1f}%;width:{gone / full * 100:.1f}%"></div>' if gone else ""
        return (f'<div class="fh-stair{" done" if done else ""}"><div class="fh-stair-top"><span>{escape(title)}</span>'
                f'<em>{note}</em></div><div class="fh-stair-bar"><div class="left" style="width:{left:.1f}%"></div>'
                f'{gone_html}{goal}</div></div>')

    rows = [stair("Şu anki fatura", f"{fmt_money(plan.current_cost)} TL", plan.current_cost,
                  done=not plan.steps and plan.reached)]
    for i, s in enumerate(plan.steps, 1):
        price = f" · cihaz ~{fmt_price(s.price)} TL" if s.price else ""
        rows.append(stair(f"{i}. {s.title}{price}", f"<b>−{fmt_money(s.saving)}</b> → {fmt_money(s.cost_after)} TL",
                          s.cost_after, s.saving, plan.reached and i == len(plan.steps)))
    if plan.reached:
        state = '<span class="ok">Hedefin içindesiniz</span>' if not plan.steps else '<span class="ok">Hedefe ulaşılıyor</span>'
    else:
        state = f'<span class="no">Hedefe {fmt_money(plan.final_cost - plan.target)} TL kalıyor</span>'
    head = (f'<div class="fh-goal"><div><b>{fmt_money(plan.final_cost)} TL</b>'
            f'<span>{"planla aylık fatura" if plan.steps else "aylık fatura"}</span></div>{state}</div>')
    return (f'<div class="fh-plan">{head}<div class="fh-stairs">{"".join(rows)}</div>'
            f'<div class="fh-stair-key"><i></i>Hedefiniz: {fmt_price(plan.target)} TL</div></div>')


def payback_text(months):
    """Geri ödeme süresini okunur yazar: 5 ay / 3,2 yıl."""
    if months < 1:
        return "1 aydan kısa sürede"
    if months < 24:
        return f"yaklaşık {months:.0f} ayda"
    return f"yaklaşık {months / 12:.0f} yılda"


def payback_html(months, quick, long):
    kind = "" if months <= quick else " long" if months > long else " mid"
    return f'<span class="fh-pay{kind}">Kendini {payback_text(months)} öder</span>'


def advice_html(icon, title, text, badge=""):
    """Öneri satırının sol tarafı. icon: _ICON_PATHS anahtarı."""
    return (f'<div class="fh-adv"><div class="fh-icon">{svg_icon(icon)}</div><div>'
            f'<div class="fh-name">{escape(title)}</div><p>{escape(text)}</p>{badge}</div></div>')


def saving_html(monthly_tl, note):
    return f'<div class="fh-save">−{fmt_money(monthly_tl)} TL/ay<small>{escape(note)}</small></div>'


def day_strip_html(zones, prices, hour):
    """24 saatlik tarife şeridi. zones: core.advice.ZONES; prices: TL/kWh; hour: şu anki saat."""
    parts = [("night", 0, zones["night"][2])] + [(k, zones[k][1], zones[k][2]) for k in ("day", "peak")] + [
        ("night", zones["night"][1], 24)]
    blocks = "".join(
        f'<div class="{k}" style="width:{(end - start) / 24 * 100:.2f}%" title="{zones[k][0]} {prices[k]:.2f} TL/kWh">'
        + (f"{zones[k][0]}<br>{prices[k]:.2f}" if end - start > 3 else "") + "</div>" for k, start, end in parts)
    marks = "".join(f'<span style="left:{h / 24 * 100:.2f}%">{h:02d}</span>' for h in (6, 17, 22))
    return (f'<div class="fh-daywrap"><div class="fh-day">{blocks}<div class="now" style="left:{(hour + .5) / 24 * 100:.1f}%"></div></div>'
            f'<div class="fh-hours">{marks}</div></div>')
