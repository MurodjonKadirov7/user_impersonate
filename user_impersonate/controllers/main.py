from odoo import fields, http
from odoo.http import request
from odoo.http.session import logout

from ..models.res_users import SESSION_IMPERSONATOR, SESSION_LOG, _switch_session_user


class ImpersonationController(http.Controller):

    @http.route('/web/impersonate/stop', type='jsonrpc', auth='user')
    def impersonate_stop(self):
        """Go back from the impersonated user to the administrator who logged in as them."""
        session = request.session
        admin_id = session.get(SESSION_IMPERSONATOR)
        if not admin_id:
            return {'url': '/odoo'}

        env = request.env
        log = env['res.users.impersonation.log'].sudo().browse(session.get(SESSION_LOG) or 0).exists()
        if log and not log.date_end:
            log.date_end = fields.Datetime.now()
        session.pop(SESSION_IMPERSONATOR, None)
        session.pop(SESSION_LOG, None)

        admin = env['res.users'].sudo().browse(admin_id).exists()
        if not admin or not admin.active or not admin._is_system():
            # The administrator lost the right meanwhile: no way back, log in again.
            logout(session, keep_db=True)
            return {'url': '/web/login'}

        _switch_session_user(session, env, admin)
        return {'url': '/odoo'}
