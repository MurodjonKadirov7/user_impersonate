from odoo import fields, models


class ResUsersImpersonationLog(models.Model):
    _name = 'res.users.impersonation.log'
    _description = 'Log-in as Another User'
    _order = 'date_start desc, id desc'
    _rec_name = 'user_id'

    impersonator_id = fields.Many2one(
        'res.users', string='Administrator', readonly=True, ondelete='set null',
        help="Who logged in as another user.")
    user_id = fields.Many2one(
        'res.users', string='Logged in as', readonly=True, ondelete='set null')
    date_start = fields.Datetime(string='Start', readonly=True, default=fields.Datetime.now)
    date_end = fields.Datetime(
        string='Back to own session', readonly=True,
        help="Empty when the administrator logged out or closed the browser instead of going back.")
    ip_address = fields.Char(string='IP address', readonly=True)
