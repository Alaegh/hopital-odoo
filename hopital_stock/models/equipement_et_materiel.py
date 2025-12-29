# -*- coding: utf-8 -*-
from odoo import api, fields, models

class EquipementEtMateriel(models.Model):
    _name = 'equipement_et_materiel'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='nom_equipement'


    ref=fields.Char(string="Référence interne")
    code=fields.Char(string="code à barre")
    priority=fields.Selection([
      ('0','urgent'),
      ('1','urgent'),
    ],string="Priority")
    vendu=fields.Boolean(string="Peut être vendu")
    achat=fields.Boolean(string="Peut être acheté")
    image=fields.Char(string="Produit Equipement")
    nom_equipement = fields.Char()
    description = fields.Char()
    date_achat = fields.Date()
    telephone = fields.Char(related="fournisseur_id.telephone")  
    num_serie = fields.Char() 
    prix = fields.Float() 
    etat = fields.Selection([     
        ('bon', 'Bon'),
        ('endommage', 'Endommage'),
        ('hors service', 'Hors Service'),
    ])
    stock_dispo = fields.Integer(string=" quantité Disponible",compute="compute_stock_total")  
    dep_id = fields.Many2one('departement',string="Departement")
    fournisseur_id = fields.Many2one('fournisseur',domain="[('type_fournisseur', '=', 'equipement_et_materiel')]")
   # salle_id=fields.Many2one("salle")
    note=fields.Text(string=" ")
    responsable=fields.Char(string="Responsable")
    poid=fields.Float(string="Poids")
    volume=fields.Float(string="volume")
    id_emplacement=fields.Many2one("emplacement")
    id_int=fields.Many2one("livraison")
    stock_ids = fields.One2many('stock_quan_emplacement', 'medicaments_id', string='Stocks',compute='add_stocks_auto',readonly=0)
    


    @api.model
    def add_stocks_auto(self):
      equipements = self.env['equipement_et_materiel'].search([])
      for equipement in equipements:
        stocks=self.env['stock_quan_emplacement'].search([('id_line.id_equi', '=', equipement.id)])
        stock_ids=[(4, stock.id) for stock in stocks]
        equipement.write({'stock_ids': stock_ids})

    @api.depends('stock_ids')
    def compute_stock_total(self):
     for rec in self:
        total_stock = 0
        for stock in rec.stock_ids:
            for line in stock.id_line:
                if rec.id == line.id_equi.id:
                    total_stock += line.quantite
        rec.stock_dispo = total_stock

