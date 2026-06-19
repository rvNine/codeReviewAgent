from review_agent.redaction import redact, redact_report


def test_masks_keyvalue_secret():
    red, hits = redact('api_key = "abcd1234efgh5678"')
    assert "abcd1234efgh5678" not in red
    assert any(h["type"] == "generic_token" for h in hits)


def test_masks_private_key_block():
    txt = "-----BEGIN PRIVATE KEY-----\nMIIBVw...\n-----END PRIVATE KEY-----"
    red, _ = redact(txt)
    assert "MIIBVw " not in red and "REDACTED" in red


def test_report_counts():
    rep = redact_report('token: "supersecretvalue"')
    assert rep["secrets_found"] >= 1
