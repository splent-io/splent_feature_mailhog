"""
Mailhog development configuration.

Overrides the mail feature's SMTP transport to point to the local
Mailhog container. This runs AFTER mail's inject_config because
UVL constraints ensure mailhog loads after mail. The keys are the ones
mail reads (MAIL_HOST, MAIL_PORT...); the sender stays mail's MAIL_FROM.
"""

import os


def inject_config(app):
    app.config.update(
        {
            "MAIL_HOST": os.getenv("MAILHOG_HOST", "splent_feature_mailhog"),
            "MAIL_PORT": int(os.getenv("MAILHOG_SMTP_PORT", "1025")),
            "MAIL_USE_TLS": False,
            "MAIL_USE_SSL": False,
            "MAIL_USERNAME": "",
            "MAIL_PASSWORD": "",
            "MAILHOG_UI_HOST_PORT": os.getenv("MAILHOG_UI_HOST_PORT", "8025"),
        }
    )
