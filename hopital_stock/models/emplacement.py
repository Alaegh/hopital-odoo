from odoo import api, fields, models

class emplacement(models.Model):
    _name = 'emplacement'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='nom'


    nom=fields.Char(string='Nom Emplacement')
    des=fields.Char(string="Description")
    type_emplacement=fields.Selection([  
        ('entrepot', 'Entrepôt'),
        ('fournisseur', 'fournisseur'),
        ('interne', 'interne'),
        
    ])
    localisation=fields.Char(string="localisation")
    id_fournisseur=fields.Many2one("fournisseur",string="Fournisseur")
    note=fields.Text(string=' ')
    stock=fields.Many2one("stock_quan_emplacement")
    
    id_trait=fields.Many2one("taritement_medicament_line")