"""SEC Company Facts client. Do not send contact details to the website."""
import gzip
import json
import os
import time
import urllib.request
from urllib.error import HTTPError, URLError
from pathlib import Path


class Edgar:
    def __init__(self, offline_cache=None):
        self.directory = Path(offline_cache) if offline_cache else None
        self.agent = os.getenv("SEC_USER_AGENT")
        if not self.directory and not self.agent:
            raise ValueError("Set SEC_USER_AGENT to a project name and contact email")
        self.last = 0

    def get(self, cik, submissions=False):
        path = f"api/xbrl/companyfacts/CIK{cik:010d}.json"
        if submissions:
            path = f"submissions/CIK{cik:010d}.json"
        if self.directory:
            with gzip.open(self.directory / path.replace("/", "_").replace(".json", ".gz")) as f:
                data = json.load(f)
        else:
            req = urllib.request.Request("https://data.sec.gov/" + path,
                                         headers={"User-Agent": self.agent, "Accept-Encoding": "gzip"})
            for attempt in range(3):
                time.sleep(max(0, self.last + .35 - time.monotonic()))
                self.last = time.monotonic()
                try:
                    with urllib.request.urlopen(req, timeout=35) as f:
                        raw = f.read()
                    data = json.loads(gzip.decompress(raw) if raw.startswith(b"\x1f\x8b") else raw)
                    break
                except (URLError, TimeoutError) as exc:
                    if attempt == 2 or isinstance(exc, HTTPError) and exc.code < 500 and exc.code != 429:
                        raise
                    time.sleep(10 * (attempt + 1))
        if int(data["cik"]) != cik or not data.get("filings" if submissions else "facts"):
            raise ValueError("Missing facts or incorrect issuer")
        return data


def filing(cik, accession):
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{accession}-index.html"
