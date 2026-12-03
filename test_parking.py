"""Checks for the pure helpers. Run: python test_parking.py (or pytest)."""

from parking import parse_registrations, redact


def test_comment_line_with_a_comma_is_skipped():
    raw = (
        "AB12345:alice@example.com\n"
        "# spare car, disabled for now\n"
        "# EF99999:alice@example.com\n"
        "cd67890:bob@example.com, AB12345:dup@example.com"
    )
    assert parse_registrations(raw) == [
        ("AB12345", "alice@example.com"),
        ("CD67890", "bob@example.com"),
    ]


def test_errors_and_output_do_not_leak_the_plate():
    try:
        parse_registrations("AB12345:a@example.com,XX1:b@example.com")
    except ValueError as exc:
        assert "entry #2" in str(exc) and "XX1" not in str(exc)
    else:
        raise AssertionError("bad plate was accepted")
    text = "Nummerplade 'ab12345' -- kvittering til A@example.com"
    assert redact(text, "AB12345", "a@example.com") == "Nummerplade '***' -- kvittering til ***"


if __name__ == "__main__":
    test_comment_line_with_a_comma_is_skipped()
    test_errors_and_output_do_not_leak_the_plate()
    print("ok")
