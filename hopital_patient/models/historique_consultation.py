from odoo import models, fields,api

class historique_consultation(models.Model):
    
    _name = 'historique_consultation'
    _description = 'historique_consultation'
    _rec_name="ref"

    ref=fields.Char(string="Reference")
    docteur=fields.Many2one('employe',string="Docteur")   
    id_pat=fields.Many2one("patient",string="Patient")
    date=fields.Datetime(string="Date")
    date_movement=fields.Datetime(string="Date Mouvement")
    statut=fields.Selection([
      ("brouillon","Brouillon"),
      ("confirmer","Confirmé"),
      ("done","Terminé"),
      ("cancelled","Annulé"),
      ("en_cour","en cours")

    ],string="Statut de Consultation",default="brouillon")
     