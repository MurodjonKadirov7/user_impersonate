from odoo import models
from odoo.http import request

from .res_users import SESSION_IMPERSONATOR


class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    def session_info(self):
        result = super().session_info()
        impersonator_id = request.session.get(SESSION_IMPERSONATOR) if request else False
        if impersonator_id:
            impersonator = self.env['res.users'].sudo().browse(impersonator_id).exists()
            result['impersonator'] = {
                'id': impersonator_id,
                'name': impersonator.name or '',
            }
        return result
