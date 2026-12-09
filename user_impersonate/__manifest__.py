# Copyright todoo.uz. License LGPL-3.
{
    'name': 'Login as User | Impersonate User without Password',
    'version': '18.0.1.0.1',
    'category': 'Extra Tools',
    'summary': 'Login as user: an administrator impersonates any internal user and sees Odoo '
               'exactly as that user does, without knowing or changing the password; red top bar, '
               'one-click way back and a log of every switch',
    'description': """
Log In as Another User
======================
A button *Log in as this user* on the user form (Settings > Users & Companies >
Users). The administrator's browser session switches to that user: same menus,
same access rights, same records. The password is neither needed nor changed.

While logged in as someone else, a red badge in the top bar says so and gives a
button to go back to the administrator's own session.

Rules:

* only administrators (Settings: Administrator) see and use the button;
* only internal, active users can be impersonated, never another administrator
  (Settings administrator or Access Rights manager);
* no chaining: an impersonated session cannot switch again;
* password, two-factor authentication and API keys of the impersonated user
  cannot be changed (the identity check is refused);
* every switch is logged: Settings > Users & Companies > Log-ins as Another User
  (who, as whom, when, from which IP, when they came back).

Everything done while impersonating is recorded under the impersonated user's
name, as Odoo has only one current user per request.
""",
    'author': 'todoo.uz',
    'website': 'https://todoo.uz',
    'support': 'info@todoo.uz',
    'license': 'LGPL-3',
    'images': ['static/description/banner.png'],
    'depends': ['web'],
    'data': [
        'security/ir.model.access.csv',
        'views/res_users_views.xml',
        'views/impersonation_log_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'user_impersonate/static/src/**/*',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
