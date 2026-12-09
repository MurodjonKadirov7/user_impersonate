from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError
from odoo.http import request

SESSION_IMPERSONATOR = 'impersonator_uid'
SESSION_LOG = 'impersonation_log_id'


def impersonation_active():
    return bool(request and request.session.get(SESSION_IMPERSONATOR))


class ResUsers(models.Model):
    _inherit = 'res.users'

    can_impersonate = fields.Boolean(
        compute='_compute_can_impersonate',
        help="The current user may log in as this user.")

    @api.depends_context('uid')
    def _compute_can_impersonate(self):
        allowed = self.env.user._is_system() and not impersonation_active()
        for user in self:
            user.can_impersonate = bool(allowed and user.id and not user._impersonation_refusal())

    def _impersonation_refusal(self):
        """Return why the current user cannot log in as ``self``, or False."""
        self.ensure_one()
        target = self.sudo()
        if target == self.env.user:
            return _("You are already logged in as this user.")
        if not target.active:
            return _("Archived users cannot be logged in as.")
        if target.share or not target._is_internal():
            return _("Only internal users can be logged in as.")
        if target._is_superuser() or target._is_system() or target._is_admin():
            return _("You cannot log in as another administrator.")
        return False

    def action_impersonate(self):
        self.ensure_one()
        admin = self.env.user
        if not admin._is_system():
            raise AccessError(_("Only administrators can log in as another user."))
        if impersonation_active():
            raise UserError(_("You are already logged in as another user. Go back to your own session first."))
        refusal = self._impersonation_refusal()
        if refusal:
            raise UserError(refusal)
        if not request:
            raise UserError(_("Logging in as another user is only possible from the browser."))

        target = self.sudo()
        log = self.env['res.users.impersonation.log'].sudo().create({
            'impersonator_id': admin.id,
            'user_id': target.id,
            'ip_address': request.httprequest.remote_addr,
        })
        session = request.session
        session[SESSION_IMPERSONATOR] = admin.id
        session[SESSION_LOG] = log.id
        _switch_session_user(session, self.env, target)
        return {'type': 'ir.actions.act_url', 'url': '/odoo', 'target': 'self'}


def _switch_session_user(session, env, user):
    """Make ``session`` belong to ``user``; the session id is renewed when the response is sent."""
    user_env = env(user=user.id)
    session.uid = user.id
    session.login = user.login
    session.context = dict(user_env['res.users'].context_get())
    session.session_token = user_env.user._compute_session_token(session.sid)
    session.should_rotate = True


class ResUsersIdentitycheck(models.TransientModel):
    _inherit = 'res.users.identitycheck'

    def _check_identity(self):
        if impersonation_active():
            raise UserError(_(
                "Passwords, two-factor authentication and API keys cannot be changed "
                "while you are logged in as another user."))
        return super()._check_identity()
