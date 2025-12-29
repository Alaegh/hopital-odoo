from odoo import api, fields, models

class receptioncommande(models.Model):
    _name = 'receptioncommande'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='id_commande'
    

    id_commande=fields.Many2one("commande")
    date_recep=fields.Datetime(string="Date reception")
    type_produit=fields.Selection([
      ('medicament','medicament'),
      ('equiment_materiel','equipement et materiel'),
     
    ],string="Type Produit")
    statut=fields.Selection([
        ('done','Terminé')
    ])
    date_commande=fields.Datetime(string="Date commande")