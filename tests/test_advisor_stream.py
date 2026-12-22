from types import SimpleNamespace as NS

import pytest

from ai.advisor import AdvisorError, stream_house, stream_scenario
from core.models import Device, House
from core.scenarios import Comparison


def text(t):
    return NS(event_type="step.delta", delta=NS(type="text", text=t))


def done(status="completed"):
    return NS(event_type="interaction.completed", interaction=NS(status=status))


class FakeStreamClient:
    def __init__(self, events=None, error=None):
        self.calls, self._events, self._error = [], events or [], error
        self.interactions = self

    def create(self, **kw):
        self.calls.append(kw)
        if self._error:
            raise self._error
        return iter(self._events)


def house():
    return House([Device("Klima", 1000, 5)])


def test_stream_yields_text_parts_in_order():
    c = FakeStreamClient([NS(event_type="step.delta", delta=NS(type="thought_summary")),
                          text("Merhaba "), text("dünya"), done()])
    assert list(stream_house(house(), client=c)) == ["Merhaba ", "dünya"]
    assert c.calls[0]["stream"] is True and "Klima" in c.calls[0]["input"]


def test_stream_scenario_prompt():
    c = FakeStreamClient([text("ok"), done()])
    list(stream_scenario("Klima -2 saat", Comparison(100, 80, 250, 200), client=c))
    assert "Klima -2 saat" in c.calls[0]["input"]


@pytest.mark.parametrize("events, message", [
    ([text("yarı"), done("incomplete")], "yarım"),
    ([done()], "boş"),
    ([NS(event_type="error", error=None)], "hata"),
])
def test_stream_bad_endings(events, message):
    with pytest.raises(AdvisorError, match=message):
        list(stream_house(house(), client=FakeStreamClient(events)))


def test_stream_service_failure():
    with pytest.raises(AdvisorError, match="ulaşılamadı"):
        list(stream_house(house(), client=FakeStreamClient(error=RuntimeError("x"))))


def test_stream_empty_house():
    with pytest.raises(AdvisorError):
        stream_house(House(), client=FakeStreamClient())
