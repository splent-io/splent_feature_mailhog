"""mailhog points mail's own SMTP keys at the Mailhog container.

It used to set MAIL_SERVER and MAIL_DEFAULT_SENDER, which mail never reads,
so in development mail kept sending to MAIL_HOST=localhost and nothing
reached Mailhog.
"""

from flask import Flask

from splent_io.splent_feature_mailhog.config import inject_config


def test_it_sets_the_keys_mail_reads(monkeypatch):
    monkeypatch.setenv("MAILHOG_HOST", "mailhog")
    monkeypatch.setenv("MAILHOG_SMTP_PORT", "1025")
    app = Flask(__name__)
    app.config.update(MAIL_HOST="smtp.example.com", MAIL_PORT=587, MAIL_USE_TLS=True)

    inject_config(app)

    assert app.config["MAIL_HOST"] == "mailhog"
    assert app.config["MAIL_PORT"] == 1025
    assert app.config["MAIL_USE_TLS"] is False
    assert app.config["MAIL_USERNAME"] == ""
    assert "MAIL_SERVER" not in app.config


def test_it_leaves_the_sender_to_mail(monkeypatch):
    app = Flask(__name__)
    app.config["MAIL_FROM"] = "no-reply@example.org"

    inject_config(app)

    assert app.config["MAIL_FROM"] == "no-reply@example.org"
