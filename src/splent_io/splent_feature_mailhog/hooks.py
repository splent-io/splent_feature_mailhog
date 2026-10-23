from splent_framework.decorators.decorators import has_role
from splent_framework.hooks.template_hooks import register_template_hook
from flask import current_app


def mailhog_sidebar_link():
    # Administrators only, as the menu registry entry: the inbox holds every
    # mail the product sent, and a plain account has no business reading it.
    if not has_role("admin"):
        return ""
    port = current_app.config.get("MAILHOG_UI_HOST_PORT", "8025")
    return (
        '<li class="sidebar-item">'
        f'<a class="sidebar-link" href="http://localhost:{port}" target="_blank">'
        '<i class="align-middle" data-feather="mail"></i> '
        '<span class="align-middle">Mailhog</span>'
        "</a>"
        "</li>"
    )


# The same entry is in the menu registry (see _register_menu in __init__.py).
# This hook stays for one minor, for the shells that still render the slot
# instead of the registry.
register_template_hook("layout.authenticated_sidebar", mailhog_sidebar_link)
