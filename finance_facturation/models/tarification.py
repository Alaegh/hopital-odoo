from odoo import models, fields,api

class tarification(models.Model):
    _name='tarification'
    _inherit=['mail.thread','mail.activity.mixin']

    nom_service=fields.Char()
    tarif=fields.Float()