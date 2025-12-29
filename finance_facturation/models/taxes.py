from odoo import fields, models

class Taxes(models.Model):
    _name = 'taxes'
    _rec_name='nom'
    _description = 'Taxes'

    nom = fields.Char(string='Nom de la taxe', required=True)
    description = fields.Text(string='Description')
    calcul = fields.Selection([
        ('pourcentage', 'Pourcentage du Prix'),
        ('fixe', 'Montant Fixe')
    ], string='Mode de calcul de la taxe', default='pourcentage')

    montant = fields.Float(string='Montant', digits=(16, 4))
    pourcentage = fields.Float(string='Pourcentage', digits=(3, 2))

    actif = fields.Boolean(string='Actif', default=True)

    type_taxe = fields.Selection([
        ('vente', 'Vente'),
        ('achat', 'Achat'),
        ('autre', 'autre')
    ], string='Type de taxe', default='vente')

    portee = fields.Selection([
        ('services', 'serivces'),
        ('biens', 'biens')
    ], string='Portée de la taxe', default='services')
    
