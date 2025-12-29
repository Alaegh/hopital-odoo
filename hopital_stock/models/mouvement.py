from odoo import api, fields, models

class mouvement(models.Model):
    _name = 'mouvement'
    _rec_name='id_mov'
    
    
    id_mov=fields.Char(string="Reference mouvement")
    type_movement=fields.Char()
    type_produit=fields.Selection([
      ('medicament','medicament'),
      ('equiment_materiel','equipement et materiel'),
    ],string="Type Produit")
    date_commande=fields.Datetime(string='Date Commande')

    date_movement=fields.Datetime(string='Date Mouvement')
    status=fields.Selection([
      ('draft', 'Brouillon'),
      ('pret', 'Pret'),
      ('cancelled', 'Annulé'),
      ('done', 'Terminé'),

    ],string="Statut ")
