from types import SimpleNamespace

import pytest

from ai import advisor
from ai.advisor import AdvisorError, explain_house, explain_scenario
from core.models import Device, House
from core.scenarios import Comparison


class FakeClient:
    def __init__(self, text="yorum", error=None, status="completed"):
        self.prompts, self._text, self._error, self._status = [], text, error, status
        self.interactions = self

    def create(self, **kw):
        if self._error:
            raise self._error
        self.prompts.append(kw["input"])
        return SimpleNamespace(output_text=self._text, status=self._status)


def house():
    return House([Device("Klima", 1000, 5), Device("Ampul", 60, 4)])


def test_prompt_contains_precomputed_numbers():
    c = FakeClient()
    assert explain_house(house(), client=c) == "yorum"
    assert "Klima: 150.0 kWh/ay" in c.prompts[0]


def test_scenario_prompt():
    c = FakeClient()
    cmp = Comparison(100, 80, 250, 200)
    explain_scenario("Klima -2 saat", cmp, client=c)
    assert "Klima -2 saat" in c.prompts[0] and "-20.0 kWh" in c.prompts[0]


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv(advisor.API_KEY_ENV, raising=False)
    with pytest.raises(AdvisorError, match="GEMINI_API_KEY"):
        explain_house(house())


def test_api_failure_becomes_advisor_error():
    with pytest.raises(AdvisorError, match="ulaşılamadı"):
        explain_house(house(), client=FakeClient(error=RuntimeError("x")))


def test_empty_house_and_empty_reply():
    with pytest.raises(AdvisorError):
        explain_house(House(), client=FakeClient())
    with pytest.raises(AdvisorError, match="boş"):
        explain_house(house(), client=FakeClient(text=""))


@pytest.mark.parametrize("status, message", [("incomplete", "yarım"), ("failed", "tamamlayamadı")])
def test_incomplete_reply_is_not_returned(status, message):
    with pytest.raises(AdvisorError, match=message):
        explain_house(house(), client=FakeClient(status=status))


def test_client_has_timeout():
    pytest.importorskip("google.genai")
    client = advisor._get_client("k")
    assert client._api_client._http_options.timeout == advisor.TIMEOUT_SECONDS * 1000
