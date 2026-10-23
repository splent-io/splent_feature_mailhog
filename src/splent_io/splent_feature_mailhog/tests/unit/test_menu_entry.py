"""Mailhog's web UI in the application shell's menu registry.

Mailhog runs in a container of its own, so the entry is an address on the
host port the product configured and not an endpoint, and it opens in a new
tab. An address has no screen whose roles it could take, so the entry names
its role, and only administrators see it. The transition hook keeps the
audience it had for its last minor: every account the signed-in sidebar is
drawn for.
"""

from contextlib import contextmanager
from types import SimpleNamespace

import pytest
from flask import Flask
from flask_login import LoginManager, login_user

from splent_framework.nav.menu_registry import clear_menus, get_menu_items, menu
from splent_io.splent_feature_mailhog import init_feature
from splent_io.splent_feature_mailhog.config import inject_config
from splent_io.splent_feature_mailhog.hooks import mailhog_sidebar_link


class _Account(SimpleNamespace):
    is_authenticated = True
    is_anonymous = False

    @property
    def is_active(self):
        return self.active

    def get_id(self):
        return str(self.id)


ADMIN = _Account(id=1, role="admin", active=True)
REFUSED = [
    _Account(id=2, role="user", active=True),
    _Account(id=3, role="staff", active=True),
    _Account(id=4, role="admin", active=False),
    None,
]
REFUSED_IDS = ["user", "staff", "inactive admin", "anonymous"]


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("MAILHOG_UI_HOST_PORT", "8125")
    clear_menus()
    app = Flask(__name__)
    app.config.update(SECRET_KEY="test", TESTING=True)
    LoginManager(app).user_loader(lambda account_id: None)
    inject_config(app)
    init_feature(app)
    yield app
    clear_menus()


@contextmanager
def serving(app, account):
    with app.test_request_context("/"):
        if account is not None:
            login_user(account, force=True)
        yield


def test_the_entry_points_at_the_configured_port(app):
    (item,) = [item for item in get_menu_items() if item.key == "mailhog"]

    assert item.href == "http://localhost:8125"
    assert item.endpoint is None
    assert item.section == "admin"
    assert item.icon == "mail"
    assert item.roles == ("admin",)
    assert item.external is True


def test_an_administrator_sees_it(app):
    with serving(app, ADMIN):
        (entry,) = menu("admin")
        assert entry["key"] == "mailhog"
        assert entry["external"] is True
        assert 'href="http://localhost:8125"' in mailhog_sidebar_link()


@pytest.mark.parametrize("account", REFUSED, ids=REFUSED_IDS)
def test_nobody_else_sees_it(app, account):
    with serving(app, account):
        assert menu("admin") == []


def test_the_transition_hook_draws_the_link_it_drew_before(app):
    with serving(app, REFUSED[0]):
        assert 'href="http://localhost:8125"' in mailhog_sidebar_link()
