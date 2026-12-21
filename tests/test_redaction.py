from rumor_to_fact.redaction import REDACTED, redact, scrub

KEY_SHAPED = "sk-or-v1-0123456789abcdef"


def test_key_shaped_text_is_replaced() -> None:
    assert redact(f"la clave {KEY_SHAPED} aparece") == f"la clave {REDACTED} aparece"


def test_a_known_secret_is_replaced_even_when_it_has_no_known_shape() -> None:
    assert redact("token=plain-secret;", ["plain-secret"]) == f"token={REDACTED};"
    assert redact("nada que ocultar", [""]) == "nada que ocultar"


def test_scrub_cleans_texts_at_any_depth_and_blanks_credential_fields() -> None:
    record = {
        "Authorization": "Bearer anything",
        "nested": [{"text": f"echo {KEY_SHAPED}", "api_key": "x"}, ("plain-secret", 7, None)],
    }

    assert scrub(record, ["plain-secret"]) == {
        "Authorization": REDACTED,
        "nested": [{"text": f"echo {REDACTED}", "api_key": REDACTED}, [REDACTED, 7, None]],
    }
