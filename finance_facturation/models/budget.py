from odoo import models, fields, api
from odoo.exceptions import ValidationError

from datetime import date, datetime



class budget(models.Model):
    _name='budget'
    _inherit=['mail.thread','mail.activity.mixin']

    montant = fields.Float(compute='_compute_montant',string="Budget total",readonly=True)
    nom_budget=fields.Char(string="Nom Bugdet")
    date_debut=fields.Date()
    date_fin=fields.Date()
    montant_dept=fields.Float(string="Montant Demander",readonly=False)
    # Departement_id=fields.Many2one("departement")
    etat_SELECTION = [
        ('en_cours', 'En Cours'),
        ('confirmer', 'Confirmé'),
    ]
    
    status_budget = fields.Selection(etat_SELECTION, string='Status de confirmation', default='en_cours')
    entree = fields.One2many('entree','budget')
    sortie = fields.One2many('sortie','budget')
    id_depte=fields.Many2one("departement",string="Departement")
    # @api.depends('entree.montant', 'sortie.montant')
    # def _calcul_budget(self):
    #  entree_records = self.env['entree'].search([])
    #  sortie_records = self.env['sortie'].search([])

    #  total_entree = sum(entree_record.montant for entree_record in entree_records)
    #  total_sortie = sum(sortie_record.montant for sortie_record in sortie_records)

    #  self.montant = total_entree - total_sortie
    @api.depends('entree.montant', 'sortie.montant', 'montant_dept')
    def _compute_montant(self):
        for record in self:
            entree_records = self.env['entree'].search([])
            sortie_records = self.env['sortie'].search([])
    
            total_entree = sum(entree_record.montant for entree_record in entree_records)
            total_sortie = sum(sortie_record.montant for sortie_record in sortie_records)
            record.montant = total_entree - total_sortie

    @api.constrains('montant_dept')
    def montant_sup(self):
       for record in self:
        if record.montant_dept>record.montant:
         raise ValidationError("Montant superieur au montant global")
    
    def create_sortie(self):
        for rec in self:
            self.env['sortie'].sudo().create({
            'departement_id': rec.id_depte.id,
            'date': fields.Datetime.now(),
            'montant': rec.montant_dept,
            'motif': 'Budget',
            })
                
                   
    @api.depends("status_budget")    
    def confirme_budget(self):
      for rec in self:
        rec.write({
                'status_budget': 'confirmer'
            })
        rec.create_sortie()
          

        # for budget_record in self:
        #     total_entree = sum(entree_record.montant for entree_record in budget_record.entree)
        #     total_sortie = sum(sortie_record.montant for sortie_record in budget_record.sortie)
        #     total_budget = total_entree - total_sortie - budget_record.budget_salaire
        #     budget_record.montant = total_budget

    class Department(models.Model):
     _inherit ='departement'

     budget_allouer = fields.One2many('budget', 'id_depte', string='Budget Alloué')