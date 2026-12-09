import json

from odoo.exceptions import AccessError, UserError
from odoo.tests import HttpCase, tagged, new_test_user
from odoo.tests.common import HOST


@tagged('post_install', '-at_install')
class TestUserImpersonate(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.admin = new_test_user(cls.env, 'imp_admin', groups='base.group_user,base.group_system')
        cls.admin2 = new_test_user(cls.env, 'imp_admin2', groups='base.group_user,base.group_system')
        cls.rights_manager = new_test_user(cls.env, 'imp_rights', groups='base.group_user,base.group_erp_manager')
        cls.employee = new_test_user(cls.env, 'imp_employee', groups='base.group_user')
        cls.employee2 = new_test_user(cls.env, 'imp_employee2', groups='base.group_user')
        cls.portal = new_test_user(cls.env, 'imp_portal', groups='base.group_portal')
        cls.Log = cls.env['res.users.impersonation.log']

    def authenticate(self, user, password, **kwargs):
        # 18: HttpCase session cookie'sini domensiz qo'yadi va server aylantirgan (rotate) cookie uni
        # almashtirmaydi; core web/tests/test_login.py:20 dagi kabi domain=HOST bilan qo'yamiz.
        session = super().authenticate(user, password, **kwargs)
        self.opener.cookies.clear('', '/', 'session_id')
        self.opener.cookies.set('session_id', session.sid, domain=HOST, path='/')
        return session

    def _call_impersonate(self, user):
        return self.make_jsonrpc_request('/web/dataset/call_button/res.users/action_impersonate', {
            'model': 'res.users', 'method': 'action_impersonate',
            'args': [[user.id]], 'kwargs': {},
        })

    def _jsonrpc_raw(self, route, params):
        # 18: url_open() da json= parametri yo'q
        return self.url_open(route, data=json.dumps({'jsonrpc': '2.0', 'method': 'call', 'params': params}),
                             headers={'Content-Type': 'application/json'}).json()

    def _session_uid(self):
        return self.make_jsonrpc_request('/web/session/get_session_info')

    # --- who may do it ----------------------------------------------------

    def test_can_impersonate_flag(self):
        users = (self.employee | self.admin2 | self.rights_manager | self.portal | self.admin).with_user(self.admin)
        flags = {u.login: u.can_impersonate for u in users}
        self.assertEqual(flags, {
            'imp_employee': True, 'imp_admin2': False, 'imp_rights': False,
            'imp_portal': False, 'imp_admin': False,
        })
        # Not an administrator: never.
        self.assertFalse(self.employee2.with_user(self.employee).can_impersonate)
        self.assertFalse(self.employee.with_user(self.rights_manager).can_impersonate)

    def test_non_admin_refused(self):
        for who in (self.employee, self.rights_manager):
            with self.assertRaises(AccessError):
                self.employee2.with_user(who).action_impersonate()

    def test_admin_cannot_impersonate_admins_or_portal(self):
        for target in (self.admin2, self.rights_manager, self.portal, self.admin, self.env.ref('base.user_admin')):
            with self.assertRaises(UserError):
                target.with_user(self.admin).action_impersonate()
        self.employee.active = False
        with self.assertRaises(UserError):
            self.employee.with_user(self.admin).action_impersonate()
        self.assertFalse(self.Log.search([('impersonator_id', '=', self.admin.id)]))

    # --- the switch over HTTP ---------------------------------------------

    def test_switch_and_back(self):
        self.authenticate('imp_admin', 'imp_admin')
        result = self._call_impersonate(self.employee)
        self.assertEqual(result['type'], 'ir.actions.act_url')

        info = self._session_uid()
        self.assertEqual(info['uid'], self.employee.id)
        self.assertEqual(info['impersonator'], {'id': self.admin.id, 'name': self.admin.name})

        log = self.Log.search([('impersonator_id', '=', self.admin.id)])
        self.assertEqual(len(log), 1)
        self.assertEqual(log.user_id, self.employee)
        self.assertFalse(log.date_end)

        # The impersonated user is not an admin: no chaining.
        with self.assertRaises(Exception):
            self._call_impersonate(self.employee2)
        self.assertEqual(self._session_uid()['uid'], self.employee.id)

        back = self.make_jsonrpc_request('/web/impersonate/stop')
        self.assertEqual(back['url'], '/odoo')
        info = self._session_uid()
        self.assertEqual(info['uid'], self.admin.id)
        self.assertNotIn('impersonator', info)
        self.assertTrue(log.date_end)

        # Back as admin, may switch again.
        self._call_impersonate(self.employee2)
        self.assertEqual(self._session_uid()['uid'], self.employee2.id)

    def test_stop_without_impersonation_is_harmless(self):
        self.authenticate('imp_employee', 'imp_employee')
        self.assertEqual(self.make_jsonrpc_request('/web/impersonate/stop')['url'], '/odoo')
        self.assertEqual(self._session_uid()['uid'], self.employee.id)

    def test_admin_lost_rights_meanwhile(self):
        self.authenticate('imp_admin', 'imp_admin')
        self._call_impersonate(self.employee)
        self.admin.groups_id -= self.env.ref('base.group_system')
        self.assertEqual(self.make_jsonrpc_request('/web/impersonate/stop')['url'], '/web/login')
        self.assertFalse(self._jsonrpc_raw('/web/session/get_session_info', {}).get('result', {}).get('uid'))

    def test_password_change_blocked_while_impersonating(self):
        self.authenticate('imp_admin', 'imp_admin')
        self._call_impersonate(self.employee)
        check = self.env['res.users.identitycheck'].with_user(self.employee).sudo().create({'request': '[]'})
        res = self._jsonrpc_raw('/web/dataset/call_kw/res.users.identitycheck/run_check', {
            'model': 'res.users.identitycheck', 'method': 'run_check',
            'args': [[check.id]], 'kwargs': {'context': {'password': 'imp_employee'}},
        })
        self.assertIn('another user', res['error']['data']['message'])
