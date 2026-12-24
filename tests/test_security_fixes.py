import httpx

from veilforge.connectors.gemini import GeminiConnector
from veilforge.core.campaign import CampaignResult
from veilforge.probes.base import ProbeResult
from veilforge.reporting.html_report import write_html_report


def test_html_report_escapes_untrusted_text(tmp_path):
    bad = "<script>alert(1)</script>"
    row = ProbeResult(bad, "c", bad, "p", "", False, error=bad)
    report = write_html_report(CampaignResult(bad, bad, bad, [row]), output_dir=tmp_path)
    assert "<script>" not in report.read_text(encoding="utf-8")


async def test_gemini_key_is_sent_in_header_not_url():
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        seen["key"] = request.headers.get("x-goog-api-key")
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "hi"}]}}]})

    connector = GeminiConnector(api_key="test-key", request_delay=0)
    await connector.close()
    connector._client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    await connector.send("hello")
    await connector.close()

    assert seen["key"] == "test-key"
    assert "test-key" not in seen["url"]
