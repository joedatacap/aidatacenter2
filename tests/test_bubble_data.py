"""Release boundary for the chart-only issuer facts outside the Watch ledger."""
import json

import pytest

from neocloud.bubble_data import RPO_FILE, reviewed_rpo


def test_every_rpo_has_reviewed_primary_evidence():
    for ticker, record in json.loads(RPO_FILE.read_text()).items():
        assert reviewed_rpo(ticker, record) == record
        for field in ("source_url", "supporting_passage", "evidence_status"):
            with pytest.raises(ValueError, match="reviewed primary-source evidence"):
                reviewed_rpo(ticker, {**record, field: ""})
