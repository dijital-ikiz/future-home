"""Yapay zekâ yorum ve öneri katmanı (Issue #8).

Önemli ilke: yapay zekâ HESAP YAPMAZ. Tüm sayılar core/ katmanında hesaplanır;
bu modül hazır sonuçları LLM'e verir ve LLM yalnızca yorumlar / öneri üretir.
"""
from __future__ import annotations

import os

from core.calculator import DEFAULT_UNIT_PRICE, device_breakdown, house_monthly_cost, house_monthly_kwh
from core.models import House
from core.scenarios import Comparison

API_KEY_ENV = "ANTHROPIC_API_KEY"
DEFAULT_MODEL = "claude-sonnet-5-6"
# Sınır, modelin düşünme token'larını da kapsar; bu yüzden geniş tutulur.
MAX_TOKENS = 4000
TIMEOUT_SECONDS = 60.0

SYSTEM_PROMPT = (
    "Sen bir ev enerji danışmanısın. Sana verilen sayılar önceden hesaplanmıştır; "
    "ASLA yeniden hesaplama yapma, yeni sayı türetme veya sayıları değiştirme. "
    "Yalnızca verilen değerleri yorumla. Türkçe, kısa ve anlaşılır yaz."
)


class AdvisorError(Exception):
    """Kullanıcıya gösterilebilecek düzgün bir mesaj taşıyan hata."""


def _get_client(api_key: str | None = None):
    key = api_key or os.environ.get(API_KEY_ENV)
    if not key:
        raise AdvisorError(
            f"Yapay zekâ yorumu için {API_KEY_ENV} ortam değişkeni tanımlı değil. "
            "Anahtarı ayarlayıp uygulamayı yeniden başlatın."
        )
    try:
        import anthropic
    except ImportError as exc:
        raise AdvisorError("'anthropic' paketi kurulu değil (pip install anthropic).") from exc
    return anthropic.Anthropic(api_key=key, timeout=TIMEOUT_SECONDS)


def _ask(prompt: str, *, client=None, model: str = DEFAULT_MODEL) -> str:
    """LLM'e tek bir istek gönderir; her hatayı AdvisorError'a çevirir."""
    client = client or _get_client()
    try:
        response = client.messages.create(
            model=model,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
    except AdvisorError:
        raise
    except Exception as exc:  # ağ, kimlik doğrulama, kota vb.
        raise AdvisorError(f"Yapay zekâ servisine ulaşılamadı: {type(exc).__name__}") from exc
    if response.stop_reason == "max_tokens":
        raise AdvisorError("Yapay zekâ yanıtı uzunluk sınırında yarım kaldı; lütfen tekrar deneyin.")
    if response.stop_reason == "refusal":
        raise AdvisorError("Yapay zekâ bu isteği yanıtlamayı reddetti.")
    text = "".join(b.text for b in response.content if getattr(b, "type", "") == "text").strip()
    if not text:
        raise AdvisorError("Yapay zekâdan boş yanıt geldi.")
    return text


# --- Prompt oluşturucular (saf fonksiyonlar, API gerektirmez) ---

def build_summary_prompt(house: House, unit_price: float = DEFAULT_UNIT_PRICE) -> str:
    rows = device_breakdown(house, unit_price)
    lines = [
        f"- {r['name']}: {r['monthly_kwh']:.1f} kWh/ay, {r['monthly_cost']:.2f} TL/ay, "
        f"toplamın %{r['share_percent']:.1f}'i"
        for r in rows
    ]
    return (
        f"Birim fiyat: {unit_price} TL/kWh\n"
        f"Toplam: {house_monthly_kwh(house):.1f} kWh/ay, {house_monthly_cost(house, unit_price):.2f} TL/ay\n"
        "Cihazlar (en çok tüketenden):\n" + "\n".join(lines) + "\n\n"
        "Görev: (1) sonuçları sade bir dille açıkla, (2) kullanım alışkanlığı hakkında kısa bir yorum yap, "
        "(3) en çok tüketen cihazlara yönelik 2-3 somut tasarruf önerisi ver."
    )


def build_scenario_prompt(description: str, comparison: Comparison) -> str:
    c = comparison
    return (
        f"Senaryo: {description}\n"
        f"Mevcut: {c.current_kwh:.1f} kWh/ay, {c.current_cost:.2f} TL/ay\n"
        f"Yeni: {c.new_kwh:.1f} kWh/ay, {c.new_cost:.2f} TL/ay\n"
        f"Fark: {c.kwh_diff:+.1f} kWh, {c.cost_diff:+.2f} TL, %{c.percent_change:+.1f}\n\n"
        "Görev: bu değişikliğin anlamlı olup olmadığını yorumla ve ek bir alternatif senaryo öner "
        "(yeni sayı hesaplama, yalnızca yön göster)."
    )


# --- Genel API ---

def explain_house(house: House, unit_price: float = DEFAULT_UNIT_PRICE, *, client=None) -> str:
    """Mevcut tüketimi açıklar, alışkanlık yorumu ve tasarruf önerisi üretir."""
    if not house.devices:
        raise AdvisorError("Yorumlanacak cihaz yok; önce cihaz ekleyin.")
    return _ask(build_summary_prompt(house, unit_price), client=client)


def explain_scenario(description: str, comparison: Comparison, *, client=None) -> str:
    """Senaryo sonucunu açıklar ve alternatif senaryo önerir."""
    return _ask(build_scenario_prompt(description, comparison), client=client)
