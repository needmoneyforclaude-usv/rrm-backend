from app.api.services import email_service as email


def test_no_smtp_host_sends_nothing(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "")
    assert email.smtp_settings() is None
    assert email.send_emails(["ion@usv.ro"], "Test", "Mesaj") == 0


def test_settings_read_from_env(monkeypatch):
    monkeypatch.setenv("SMTP_HOST", "smtp.usv.ro")
    monkeypatch.setenv("SMTP_PORT", "25")
    monkeypatch.setenv("SMTP_USER", "rrm@usv.ro")
    monkeypatch.delenv("SMTP_FROM", raising=False)
    monkeypatch.setenv("SMTP_TLS", "false")
    settings = email.smtp_settings()
    assert settings["port"] == 25
    assert settings["sender"] == "rrm@usv.ro"
    assert settings["tls"] is False


def test_message_has_prefix_and_body():
    message = email.build_message("rrm@usv.ro", "ion@usv.ro",
                                  "Rezervare aprobata", "Sala C105")
    assert message["Subject"] == "[RRM] Rezervare aprobata"
    assert message["To"] == "ion@usv.ro"
    assert "Sala C105" in message.get_content()
