from odoo import models,fields,api

class planning(models.Model):
    _name='planning'
    type_planning=fields.Selection([('analyse', 'Analyse'),
        ('demande', 'Demande')],readonly=True)
    date_realisation=fields.Datetime(string='date a realiser',readonly=True)
    
    demande_id=fields.Many2one('demande_analyse',string="Demande d'analyse",readonly=True)
    analyse_id=fields.Many2one('test_analyse',readonly=True)
    