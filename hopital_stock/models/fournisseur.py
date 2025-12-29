# -*- coding: utf-8 -*-
from odoo import api, fields, models

class fournisseur(models.Model):
    _name = 'fournisseur'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='nom_fornisseur'

    nom_fornisseur = fields.Char(string="Nom Fournisseur")  
    type_fournisseur=fields.Selection([
        ('equipement_et_materiel','equipement et materiel'),
        ('medicament','medicament')
    ],required=1)
    adresse = fields.Char()
    telephone = fields.Char()
    ville=fields.Char()
    mail = fields.Char() 
    status_fournisseur = fields.Char()
    historique_commande = fields.Text(string=" ") 
    note = fields.Text(string=" ")
    medicament_ids=fields.One2many('medicament','fournisseur_id')
    equipement_ids=fields.One2many('equipement_et_materiel','fournisseur_id')
    