from odoo import api, fields, models
from odoo.exceptions import ValidationError

class Salaire(models.Model):
    _name = 'salaire'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='id_emp'

    id_emp=fields.Many2one("employe",string="Employé(e)")
    salaire_base=fields.Float(string="Salaire de Base",compute='_compute_prime', store=True,readonly=False)
    prime=fields.Float(string="Prime",compute='_compute_prime', store=True)
    salaire=fields.Float(compute='_compute_salaire', store=True,string="Salaire Total")
    heure=fields.Integer(string="Heures de Travail(par mois)",compute="add_hours_work",readonly=0)
    heure_travaille=fields.Integer(string="Heures Travaillés(par mois)",compute="time_work",readonly=0)
    heure_semaine=fields.Integer(string="Heures Travaillés(par semaine)",compute="add_hours_work_week",readonly=0)
    methode_paie=fields.Selection([
      ('cash', 'Espèces'),
      ('bank_transfer', 'Virement bancaire'),
      
    ],string='Methode payement')
    num=fields.Char(string="N° compte")
    date=fields.Date(string="Date de paie")
    absc_id=fields.Many2one("conge_abscence",readonly=1)
    abscence=fields.Float(related="absc_id.absc")
    
    @api.onchange("id_emp")
    def get_abs_num(self):
       for rec in self:
           if rec.id_emp:
             absence = self.env['conge_abscence'].search([('id_emp', '=', rec.id_emp.id)], order='absc desc', limit=1)
             if absence:
                rec.absc_id=absence.id 

    @api.constrains('salaire_base')
    def budget_salaire(self):
        for rec in self:
            budget_records = self.env['budget'].search([('nom_budget', '=', 'salaire')])
            if budget_records:
                budget_sal = sum(budget_records.mapped('montant_dept'))
                all_salaire = sum(self.env['salaire'].search([]).mapped('salaire_base'))  # Replace 'some_model' with the actual model name

                # Calculate the total salary if the current record's salary is included
                total_salaire_with_current = all_salaire + rec.salaire_base

                if total_salaire_with_current > budget_sal:
                    raise ValidationError("Les salaires atteignent leur maximum budget")

            
    @api.depends("id_emp")
    def add_hours_work(self):
      for rec in self :
        if rec.id_emp.type_employe == "docteur":
          rec.heure=160
        elif rec.id_emp.type_employe == "infermier":
          rec.heure=120
        elif rec.id_emp.type_employe == "receptioniste":
          rec.heure=120
        elif rec.id_emp.type_employe == "ouvrier":
          rec.heure=80

    @api.depends('heure','abscence')
    def time_work(self):
      for rec in self:
        rec.heure_travaille=rec.heure-rec.abscence      

    @api.depends("heure")
    def add_hours_work_week(self):
      for rec in self :
        if rec.id_emp.type_employe == "docteur":
          rec.heure_semaine=rec.heure_travaille/4
        elif rec.id_emp.type_employe == "infermier":
          rec.heure_semaine=rec.heure_travaille/4
        elif rec.id_emp.type_employe == "receptioniste":
          rec.heure_semaine=rec.heure_travaille/4
        elif rec.id_emp.type_employe == "ouvrier":
          rec.heure_semaine=rec.heure_travaille/4






    @api.depends('heure','abscence','prime')
    def _compute_prime(self):
        for record in self:
            if record.id_emp.type_employe == "docteur":
               record.salaire_base = 25000
               heure_plus = record.heure - 160
               if heure_plus > 0:
                 record.prime = 500 * heure_plus
               else:
                record.prime =0
               
               if record.abscence > 0:
                 record.salaire_base -= 150 * record.abscence
            elif record.id_emp.type_employe == "infermier":
               record.salaire_base = 8000
               heure_plus = record.heure - 120
               if heure_plus > 0:
                 record.prime = 300 * heure_plus
               else:
                record.prime =0
               
             
               if record.abscence > 0:
                 record.salaire_base -= 100 * record.abscence
            
            elif record.id_emp.type_employe == "receptioniste":
               record.salaire_base = 6000
               heure_plus = record.heure - 120
               if heure_plus > 0:
                 record.prime = 200 * heure_plus
               else:
                record.prime =0
             
               if record.abscence > 0:
                 record.salaire_base -= 100 * record.abscence

            elif record.id_emp.type_employe == "ouvrier":
               record.salaire_base = 5000
               heure_plus = record.heure - 80
               if heure_plus > 0:
                 record.prime = 200 * heure_plus
               else:
                record.prime =0
             
               if record.abscence > 0:
                 record.salaire_base -= 100 * record.abscence

              


              
          
    @api.onchange('salaire_base','prime')
    def _compute_salaire(self):
        for record in self:
            record.salaire=record.salaire_base+record.prime

    @api.onchange('id_emp')
    def _onchange_id_emp(self):
     for record in self:
        
        record.prime = 0
        record.absc_id=""

    @api.depends('absc_id', 'id_emp')
    def _compute_salaire_base(self):
      for record in self:
          if  record.absc_id and record.id_emp.type_employe == "docteur":
              record.salaire_base = 25000
          if record.absc_id and record.id_emp.type_employe == "infermier":
              record.salaire_base = 8000

          if record.absc_id and record.id_emp.type_employe == "receptioniste":
              record.salaire_base = 6000

          if record.absc_id and record.id_emp.type_employe == "receptioniste":
              record.salaire_base = 5000


    
           

