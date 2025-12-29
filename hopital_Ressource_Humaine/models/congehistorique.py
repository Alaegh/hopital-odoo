from odoo import api, fields, models
from odoo.exceptions import ValidationError
from datetime import timedelta

class Conge_historique(models.Model):
    _name = 'conge_historique'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'id_emp'

    id_emp = fields.Many2one("employe", string="Employé(e)")
    type_abscence = fields.Selection([
        ('annual_leave', 'Congé annuel'),
        ('sick_leave', 'Congé maladie'),
        ('unpaid_leave', 'Congé sans solde'),
        ('maternity_leave', 'Congé maternité'),
        ('paternity_leave', 'Congé paternité'),
    ], string='Type de congé')
    status = fields.Selection([
        ('draft', 'Brouillon'),
        ('approved', 'Approuvé'),
        ('rejected', 'Rejeté'),
    ], default="draft")
    remplacant = fields.Many2one("employe", string="Remplaçant")
    date_deb = fields.Date(string="Date début")
    date_fin = fields.Date(string="Date fin")
    jours = fields.Integer(string="Jours")
    raison_reject=fields.Text()