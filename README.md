# Login as User

A free Odoo 18 module: an administrator logs in as an ordinary user to see
Odoo exactly as that user does, without knowing or changing the password.

![Login as User](user_impersonate/static/description/banner.png)

A **Log in as this user** button on the user form switches the administrator's
browser session to that user: same menus, same access rights, same records.
While logged in as someone else, the whole top bar turns red and a **Back to my
account** button returns to the administrator's own session.

- Only Settings administrators see the button.
- Only active internal users can be logged in as, never another administrator
  or access rights manager; an impersonated session cannot switch again.
- The password, two-factor authentication and API keys of the impersonated user
  cannot be changed while impersonating.
- Every switch is logged: Settings > Users & Companies > Log-ins as Another User.

Everything done while impersonating is recorded under the impersonated user's
name, as Odoo has only one current user per request.

- Odoo 18 Community and Enterprise; depends on `web` only.
- Translations: English, Russian, Uzbek (Odoo 18 has no Uzbek language until you add it).

## Installation

Download the module from Odoo Apps, copy the `user_impersonate` folder into a
directory on your `addons_path`, restart Odoo, update the Apps list and install
**Login as User**.

## Usage

1. **Settings > Users & Companies > Users**, open an internal user.
2. Click **Log in as this user** and confirm.
3. Click **Back to my account** in the red top bar to return.

## License

LGPL-3. See [LICENSE](LICENSE).

## Author

[todoo.uz](https://todoo.uz)
