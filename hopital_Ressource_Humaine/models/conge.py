from odoo import api, fields, models
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta

class Conge(models.Model):
    _name = 'conge'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'id_emp'

    id_emp = fields.Many2one("employe", string="Employé(e)", required=True)
    type_abscence = fields.Selection([
        ('annual_leave', 'Congé annuel'),
        ('sick_leave', 'Congé maladie'),
        ('unpaid_leave', 'Congé sans solde'),
        ('maternity_leave', 'Congé maternité'),
        ('paternity_leave', 'Congé paternité'),
    ], string='Type de congé')
    status = fields.Selection([
        ('draft', 'Brouillon'),
        ('approved', 'Approuvé'),
        ('rejected', 'Rejeté'),
    ], default="draft")
    remplacant = fields.Many2one("employe", string="Remplaçant")
    date_deb = fields.Date(string="Date début")
    date_fin = fields.Date(string="Date fin")
    jours = fields.Integer(string="Jours", compute='_compute_jours')
    raison_reject = fields.Text()

    @api.depends('date_deb', 'date_fin')
    def _compute_jours(self):
        for record in self:
            if record.date_deb and record.date_fin:
                delta = record.date_fin - record.date_deb
                record.jours = delta.days + 1  # Inclure la date de début dans le calcul
            else:
                record.jours = 0

    def conge_annuel(self):
        conge_records = self.search([
            ('id_emp', '=', self.id_emp.id),
            ('type_abscence', '=', 'annual_leave'),
            ('status', '=', 'approved')
        ])
        total_jours_conge = sum(conge_records.mapped('jours'))
        return total_jours_conge

    def action_approve(self):
        for rec in self:
            if rec.type_abscence == 'annual_leave':
                approve = rec.conge_annuel()
                remaining_days = 18 - approve

                # Calculer la durée demandée
                requested_days = rec.jours

                if (datetime.now().date() - rec.id_emp.date_embauche) <= timedelta(days=6*30):
                    rec.status = 'rejected'
                    rec.raison_reject = "L'employé doit avoir plus de 6 mois d'ancienneté dans l'entreprise"
                elif approve >= 18:
                    rec.status = 'rejected'
                    rec.raison_reject = "La durée dépasse 18 jours de congé annuel"
                elif requested_days > remaining_days:
                    rec.status = 'rejected'
                    rec.raison_reject = "La durée demandée dépasse les jours de congé annuel restants"
                else:
                    rec.status = 'approved'

            elif rec.type_abscence == 'maternity_leave' and rec.jours > 98:
                rec.status = 'rejected'
                rec.raison_reject = 'La durée dépasse 14 semaines (98 jours)'
            elif rec.type_abscence == 'paternity_leave' and rec.jours > 15:
                rec.status = 'rejected'
                rec.raison_reject = 'La durée dépasse 15 jours'
            else:
                rec.status = 'approved'

            self.env['conge_historique'].sudo().create({
                'id_emp': rec.id_emp.id,
                'type_abscence': rec.type_abscence,
                'status': rec.status,
                'date_deb': rec.date_deb,
                'date_fin': rec.date_fin,
                'jours': rec.jours,
                'raison_reject': rec.raison_reject,
            })

    def action_reject(self):
        for rec in self:
            rec.status = 'rejected'
            self.env['conge_historique'].sudo().create({
                'id_emp': rec.id_emp.id,
                'type_abscence': rec.type_abscence,
                'status': rec.status,
                'date_deb': rec.date_deb,
                'date_fin': rec.date_fin,
                'jours': rec.jours,
                'raison_reject': rec.raison_reject,
            })

    @api.model
    def delete_year_records(self):
        absences_to_delete = self.search([])
        absences_to_delete.unlink()