from odoo import api, fields, models

class sortiemedi(models.Model):
    _name = 'sortiemedi'
    _description = 'Sortie de Medicament'
    _rec_name = 'ref'


    ref = fields.Char(string="Référence", required=True)
    patient = fields.Char(string="Patient", required=True)
    medicament = fields.Char(string="Médicaments", required=True)
    quantite = fields.Integer(string="Quantité", required=True)
    date = fields.Datetime(string="Date", required=True, default=fields.Datetime.now)
    date_mouvement = fields.Datetime(string="Date Mouvement", required=True, default=fields.Datetime.now)