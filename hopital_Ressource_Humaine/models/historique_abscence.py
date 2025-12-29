from odoo import api, fields, models
from odoo.exceptions import ValidationError

class historique_abscence(models.Model):
    _name = 'historique_abscence'

    id_emp=fields.Many2one("employe")   
    type_abscence=fields.Selection([
        ('abscence','Non justifié'),
        ('abscence_justify', 'justifié'),
        

    ])
    date_deb=fields.Date(string="Date debut")
    date_fin=fields.Date(string="Date fin")
    duree=fields.Float(string="Durée") 
    Raison=fields.Char(string="Raison d'abscence")
    absc=fields.Float(qtring="Durée abscence Total")
    mois=fields.Char(string="le mois d'abscence")

    