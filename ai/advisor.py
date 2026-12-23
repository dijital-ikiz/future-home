"""Yapay zekâ yorum ve öneri katmanı (Issue #8).

Önemli ilke: yapay zekâ HESAP YAPMAZ. Tüm sayılar core/ katmanında hesaplanır;
bu modül hazır sonuçları LLM'e verir ve LLM yalnızca yorumlar / öneri üretir.
"""
from __future__ import annotations

import os

from core.calculator import DEFAULT_UNIT_PRICE, device_breakdown, house_monthly_cost, house_monthly_kwh
from core.models import House
from core.scenarios import Comparison

API_KEY_ENV = "GEMINI_API_KEY"
DEFAULT_MODEL = "gemini-3.5-flash-lite"  # ücretsiz katmanda kullanılabilir
# Sınır, modelin düşünme token'larını da kapsar; bu yüzden geniş tutulur.
MAX_TOKENS = 4000
TIMEOUT_SECONDS = 60

SYSTEM_PROMPT = (
    "Sen bir ev enerji danışmanısın. Sana verilen sayılar önceden hesaplanmıştır; "
    "ASLA yeniden hesaplama yapma, yeni sayı türetme veya sayıları değiştirme. "
    "Yalnızca verilen değerleri yorumla. Türkçe, kısa ve anlaşılır yaz; "
    "yanıtın en fazla 120 kelime olsun."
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
        from google import genai
        from google.genai import types
    except ImportError as exc:
        raise AdvisorError("'google-genai' paketi kurulu değil (pip install google-genai).") from exc
    options = types.HttpOptions(timeout=TIMEOUT_SECONDS * 1000)  # milisaniye
    return genai.Client(api_key=key, http_options=options)


def _ask(prompt: str, *, client=None, model: str = DEFAULT_MODEL) -> str:
    """LLM'e tek bir istek gönderir; her hatayı AdvisorError'a çevirir."""
    client = client or _get_client()
    try:
        response = client.interactions.create(
            model=model,
            system_instruction=SYSTEM_PROMPT,
            input=prompt,
            generation_config={"max_output_tokens": MAX_TOKENS, "thinking_level": "low"},
            store=False,  # yanıtlar sunucuda saklanmasın
        )
    except AdvisorError:
        raise
    except Exception as exc:  # ağ, kimlik doğrulama, kota vb.
        raise AdvisorError(f"Yapay zekâ servisine ulaşılamadı: {type(exc).__name__}") from exc
    if response.status == "incomplete":
        raise AdvisorError("Yapay zekâ yanıtı yarım kaldı; lütfen tekrar deneyin.")
    if response.status != "completed":
        raise AdvisorError("Yapay zekâ bu isteği tamamlayamadı.")
    text = (response.output_text or "").strip()
    if not text:
        raise AdvisorError("Yapay zekâdan boş yanıt geldi.")
    return text


def _stream(prompt: str, *, client=None, model: str = DEFAULT_MODEL):
    """Yanıtı parça parça döndürür (ekranda yazılıyormuş gibi akar).

    Her hata AdvisorError'a çevrilir. Akış biçimi beklenmedik çıkarsa
    (ör. kütüphane sürümü farklıysa) yanıt tek seferde alınır.
    """
    client = client or _get_client()
    status, got_text = None, False
    try:
        events = client.interactions.create(
            model=model,
            system_instruction=SYSTEM_PROMPT,
            input=prompt,
            generation_config={"max_output_tokens": MAX_TOKENS, "thinking_level": "low"},
            store=False,
            stream=True,
        )
        for event in events:
            kind = getattr(event, "event_type", None)
            if kind == "step.delta":
                delta = getattr(event, "delta", None)
                if getattr(delta, "type", None) == "text" and delta.text:
                    got_text = True
                    yield delta.text
            elif kind == "error":
                raise AdvisorError("Yapay zekâ servisi bir hata döndürdü; lütfen tekrar deneyin.")
            elif kind == "interaction.completed":
                status = getattr(event.interaction, "status", None)
    except AdvisorError:
        raise
    except (TypeError, AttributeError):
        if got_text:
            raise AdvisorError("Yapay zekâ yanıtı yarım kaldı; lütfen tekrar deneyin.")
        yield _ask(prompt, client=client, model=model)  # akışsız yedek yol
        return
    except Exception as exc:  # ağ, kimlik doğrulama, kota vb.
        raise AdvisorError(f"Yapay zekâ servisine ulaşılamadı: {type(exc).__name__}") from exc
    if status == "incomplete":
        raise AdvisorError("Yapay zekâ yanıtı yarım kaldı; lütfen tekrar deneyin.")
    if status not in (None, "completed"):
        raise AdvisorError("Yapay zekâ bu isteği tamamlayamadı.")
    if not got_text:
        raise AdvisorError("Yapay zekâdan boş yanıt geldi.")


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
        "Görev: (1) sonucu tek cümleyle özetle, (2) kullanım alışkanlığı hakkında tek cümlelik bir yorum yap, "
        "(3) en çok tüketen cihazlara yönelik 2-3 kısa madde halinde somut tasarruf önerisi ver. "
        "Toplam en fazla 120 kelime."
    )


def build_scenario_prompt(description: str, comparison: Comparison) -> str:
    c = comparison
    return (
        f"Senaryo: {description}\n"
        f"Mevcut: {c.current_kwh:.1f} kWh/ay, {c.current_cost:.2f} TL/ay\n"
        f"Yeni: {c.new_kwh:.1f} kWh/ay, {c.new_cost:.2f} TL/ay\n"
        f"Fark: {c.kwh_diff:+.1f} kWh, {c.cost_diff:+.2f} TL, %{c.percent_change:+.1f}\n\n"
        "Görev: bu değişikliğin anlamlı olup olmadığını 2-3 cümleyle yorumla ve ek bir alternatif senaryo öner "
        "(yeni sayı hesaplama, yalnızca yön göster). Toplam en fazla 80 kelime."
    )


def build_advice_prompt(facts: list[str]) -> str:
    """Akıllı öneriler için istek; facts, core/advice.py sonuçlarının hazır cümleleridir."""
    return (
        "Bu ev için hesaplanmış tasarruf önerileri:\n" + "\n".join(f"- {f}" for f in facts) + "\n\n"
        "Görev: (1) nereden başlanması gerektiğini nedeniyle söyle, (2) geri ödemesi çok uzun olan bir "
        "yatırım varsa uyar, (3) uygulamayı kolaylaştıracak 2 kısa ipucu ver. "
        "Yeni sayı hesaplama. Toplam en fazla 120 kelime."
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


def stream_house(house: House, unit_price: float = DEFAULT_UNIT_PRICE, *, client=None):
    """explain_house'un akan sürümü: metni parça parça döndürür."""
    if not house.devices:
        raise AdvisorError("Yorumlanacak cihaz yok; önce cihaz ekleyin.")
    return _stream(build_summary_prompt(house, unit_price), client=client)


def stream_scenario(description: str, comparison: Comparison, *, client=None):
    """explain_scenario'nun akan sürümü: metni parça parça döndürür."""
    return _stream(build_scenario_prompt(description, comparison), client=client)


def stream_advice(facts: list[str], *, client=None):
    """Akıllı önerileri açıklar (akan sürüm)."""
    return _stream(build_advice_prompt(facts), client=client)
