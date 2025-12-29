from odoo import models, fields

class fonction(models.Model):
    _name = 'fonction'
    _inherit=['mail.thread','mail.activity.mixin']

    id_emp = fields.Many2one("employe", string="Employe")
    fonction = fields.Char( string="Function", store=True)
