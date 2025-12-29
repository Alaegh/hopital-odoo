from odoo import models, fields,api

class sortie(models.Model):
    _name='sortie'
    _inherit=['mail.thread','mail.activity.mixin']

    motif=fields.Char()
    date=fields.Datetime()
    montant=fields.Float()
    budget=fields.Many2one('budget')
    departement_id = fields.Many2one('departement', string='Departement')
    month = fields.Char(string='Month', compute='_compute_month', store=True)

    @api.depends('date')
    def _compute_month(self):
        for record in self:
            if record.date:
                record.month = record.date.strftime('%B')
            else:
                record.month = ''
    # class Department(models.Model):
    #  _inherit ='departement'
    #  sortie_id= fields.One2many('sortie','departement_id')