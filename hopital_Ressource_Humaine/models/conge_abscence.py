from odoo import api, fields, models
from odoo.exceptions import ValidationError
import calendar
from datetime import datetime, timedelta

class conge_abscence(models.Model):
    _name = 'conge_abscence'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='id_emp'

    id_emp=fields.Many2one("employe",string="Employé(e)")   
    type_abscence=fields.Selection([
        ('abscence','Non justifié'),
        ('abscence_justify', 'justifié'),
        

    ])
    date_deb=fields.Date(string="Date debut")
    date_fin=fields.Date(string="Date fin")
    duree=fields.Float(string="Durée") 
    Raison=fields.Char(string="Raison d'abscence")
    absc=fields.Float(compute="get_abs_num",string="Abscent Totale",store=True,readonly=False)
    

    @api.onchange("id_emp","duree")
    def get_abs_num(self):
       for rec in self:
          if rec.id_emp:
              all_abs = 0
              absences = self.env['conge_abscence'].search([('id_emp', '=', rec.id_emp.id),('type_abscence', '=', 'abscence')])
              for absence in absences:
                  all_abs += absence.duree
              rec.absc = all_abs + (rec.duree if rec.type_abscence == 'abscence' else 0)


    @api.model
    def create(self, vals):
        res = super(conge_abscence, self).create(vals)
        res.add_history()
        return res

    def add_history(self):
        abscence = self.env['historique_abscence'].sudo()
        for rec in self:
                current_month = datetime.now().month
                month_name = calendar.month_name[current_month]
                abscence.create({
                    'id_emp': rec.id_emp.id,
                    'type_abscence': rec.type_abscence,
                    'date_deb': rec.date_deb,
                    'date_fin': rec.date_fin,
                    'duree': rec.duree,
                    'Raison': rec.Raison,
                    'absc': rec.absc,
                    'mois':month_name,
                    
                })

    # @api.model
    # def delete_monthly_records(self):
    #     first_day_of_month=datetime.today().replace(day=1)
    #     last_day_of_previous_month=first_day_of_month-timedelta(days=1)
    #     absences_to_delete=self.search([
    #         '|',
    #         ('date_deb', '<=', last_day_of_previous_month),
    #         ('date_fin', '<=', last_day_of_previous_month)
    #     ])
    #     absences_to_delete.unlink()
    
    @api.model
    def delete_monthly_records(self):
        absences_to_delete = self.search([])
        absences_to_delete.unlink()

