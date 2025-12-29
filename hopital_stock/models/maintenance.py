# -*- coding: utf-8 -*-
from odoo import api, fields, models

class Maintenance(models.Model):
    _name = 'maintenance'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='id_equi'
    
    priority=fields.Selection([
      ('0','urgent'),
      ('1','urgent'),
    ],string="Priority")
    description = fields.Char(string='Description')
    type_main = fields.Selection([
       ('corrective', 'Maintenance corrective'),
        ('preventive', 'Maintenance préventive'),
        ('ameliorative', 'Maintenance améliorative'),
        ('inspection', 'Inspection régulière'),
        ('nettoyage', 'Nettoyage périodique'),
        ('calibration', 'Calibration des équipements'),
        ('remplacement_piece', 'Remplacement de pièce'),
    ], string='Type de maintenance')
    
    priorite = fields.Selection([
        ('basse', 'Basse'),
        ('moyenne', 'Moyenne'),
        ('haute', 'Haute'),
    ], string='Priorité')

    date_debut = fields.Date(string='Date de début')
    date_fin = fields.Date(string='Date de fin')
    type_technicien = fields.Selection([
        ('interne', 'Interne'),
        ('externe', 'Externe'),
    ], string='Type de technicien')
    
    technicien1 = fields.Char(string='Nom technicien')
    societe_technicien = fields.Char(string='Société')
   # id_tech = fields.Many2one("employe", string='Nom Technicien')
    prix_maintenance = fields.Integer(string='Prix de maintenance')
    id_equi = fields.Many2one("equipement_et_materiel", string='Équipement ou matériel')
    note=fields.Text(string=" ")
