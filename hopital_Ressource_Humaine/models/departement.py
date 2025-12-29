from odoo import models, fields


class Department(models.Model):
    _name = 'departement'
    _rec_name = 'nom_dept'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    nom_dept = fields.Char(string='Nom Departement')
    nom_chef = fields.Many2one("employe",string='Nom Chef')
    services = fields.Text(string='Services')
    nbr_personne = fields.Integer(string='Nombre Personne',compute="count_depart")
    # budget_allouer = fields.One2many('budget', 'id_depte', string='Budget Alloué')
    ids_employes = fields.One2many('employe', 'id_dep', string='Les Employés')
    # sortie_id= fields.One2many('sortie','departement_id')
    # entree_id= fields.One2many('entree','departement_id')

    
    # class sortie(models.Model):
    #  _inherit = 'sortie'
    #  departement_id = fields.Many2one('departement', string='Departement') 

    # class entree(models.Model):
    #  _inherit = 'entree'
     
    #  departement_id = fields.Many2one('departement', string='Departement')

    # class budget(models.Model):
    #  _inherit = 'budget'
    #  id_depte=fields.Many2one("departement",string="Departement")

    def count_depart(self):
        for rec in self :
            count=0
            for record in rec.ids_employes:
                count=count+1
            rec.nbr_personne=count
