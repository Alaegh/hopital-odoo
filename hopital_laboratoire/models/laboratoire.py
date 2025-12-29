from odoo import api, fields, models

class laboratoire(models.Model):
    _name = 'laboratoire'
    _rec_name='nom_laboratoire'

    nom_laboratoire= fields.Char()
    adresse = fields.Char()
    telephone = fields.Char()
    ville=fields.Char()
    mail = fields.Char() 
    specialite = fields.Char()
    equipement_dispo = fields.Char() 
    horaire_ouverture=fields.Char() 
    status_certification= fields.Selection([
    ('draft', 'Brouillon'),
    ('confirmed', 'Confirmé'),
    ('cancelled', 'Annulé'),
    ], string='Statut de certification')
    nombre_personne_labo=fields.Integer()
    responsable_laboratoire=fields.Char()
    test=fields.One2many("test_analyse","laboratoire")
    groups_id = fields.Many2many('res.groups', string='User Groups')