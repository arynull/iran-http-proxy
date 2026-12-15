import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import proxy_checker
from proxy_checker import ProxyScraper


def test_help_exits_without_scanning(capsys):
    with pytest.raises(SystemExit) as exc:
        proxy_checker.main(["--help"])
    assert exc.value.code == 0
    assert "--target" in capsys.readouterr().out


def test_no_proxies_clears_stale_output_and_fails(tmp_path, monkeypatch):
    output = tmp_path / "working_proxies.txt"
    output.write_text("http://stale.example:8080\n")
    scraper = ProxyScraper([], output_path=str(output))
    monkeypatch.setattr(scraper, "fetch_proxies", lambda: [])
    assert scraper.run() == 1
    assert output.read_text() == ""


def test_working_proxy_is_saved_and_succeeds(tmp_path, monkeypatch):
    output = tmp_path / "working_proxies.txt"
    scraper = ProxyScraper([], output_path=str(output), max_workers=1)
    monkeypatch.setattr(scraper, "fetch_proxies", lambda: ["http://proxy.example:8080"])
    monkeypatch.setattr(scraper, "check_connectivity", lambda proxy, url: True)
    assert scraper.run() == 0
    assert output.read_text() == "http://proxy.example:8080\n"
