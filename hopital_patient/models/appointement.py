from odoo import api, fields, models, _
from odoo.exceptions import UserError
import logging
from datetime import datetime
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)     

class Appointment(models.Model):
    _name = 'appointement'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    
    id_pat = fields.Many2one('patient', string="Patient", required=True, tracking=True)
    docteur = fields.Many2one('employe', string="Docteur", required=True, tracking=True,domain="[('type_employe', '=', 'docteur')]")
    type_appointment = fields.Selection([
        ('consultation', 'Consultation'),
       
    ], string="Type de rendez-vous", required=True, tracking=True)
    date_today = fields.Datetime(default=fields.Datetime.now, string="Date", readonly=True)
    date_appointment = fields.Datetime(string='Date du Rendez-vous', required=True, tracking=True)
    description = fields.Char(string="Description")
    note = fields.Text(string="Note")
    prix = fields.Float(string="Prix", required=True)
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('confirmed', 'Confirmé'),
        ('done', 'Réalisé'),
        ('canceled', 'Annulé')
    ], string="Statut", default='draft', tracking=True)
    consultation_created = fields.Boolean(string="Consultation Créée", default=False)
    traitement_created = fields.Boolean(string="traitement Créée", default=False)
    consultation_id = fields.Many2one('consultation', string="Consultation", readonly=True)
    traitement_id = fields.Many2one('traitement', string="Consultation", readonly=True)
    duree=fields.Integer(string='Durée Traitement en (min)')
    Noter=fields.Text(string="NOTER BIEN",default=" Veuillez ajouter les médicaments et type de traitement nécessaires au traitement. C'est obligatoire !!!!!! ",readonly=1)
    id_dossier=fields.Many2one("dossierpatient")

    @api.constrains('id_dossier')
    def check_dossier(self):
        for rec in self:
            if rec.id_dossier and rec.id_dossier.statut_dossier == "fermé":
                raise ValidationError(" le dossier est fermé ne peut se modifie veuillez ouvrir le dossier pour modifier.")



    @api.onchange("id_pat")
    def get_doosier_auto(self):
     for rec in self:
        if rec.id_pat:
            dossier_patient = self.env['dossierpatient'].search([('id_pat', '=', rec.id_pat.id)], limit=1)
            if dossier_patient:
                rec.id_dossier = dossier_patient.id
            else:
                rec.id_dossier=""
    @api.model
    def create(self, vals):
        date_appointment_str = vals.get('date_appointment')
        if date_appointment_str:
            date_appointment = fields.Datetime.from_string(date_appointment_str)
            if date_appointment < fields.Datetime.now():
                raise UserError(_("La date du rendez-vous ne peut pas être dans le passé."))

        appointment = super(Appointment, self).create(vals)
        if appointment.type_appointment == 'consultation':
            consultation = self.env['consultation'].create({
                'id_pat': appointment.id_pat.id,
                'docteur': appointment.docteur.id,
                'date': appointment.date_appointment,
                'statut': 'brouillon',
                'raison_consultation': appointment.description,
                'prix_consultation': appointment.prix,
                'id_dossier': appointment.id_dossier.id,
            })
            appointment.consultation_id = consultation.id
            appointment.consultation_created = True

        elif appointment.type_appointment == 'traitement':
            traitement = self.env['traitement'].create({
                'id_pat': appointment.id_pat.id,
                'id_docteur': appointment.docteur.id,
                'date_traitement': appointment.date_appointment,
                'statut': 'brouillon',
                'description_traitement': appointment.description,
                'prix_traitement': appointment.prix,
                'duree_traitement': appointment.duree,
                'id_dossier': appointment.id_dossier.id,
            })
            appointment.traitement_id = traitement.id
            appointment.traitement_created = True
           

        return appointment
        
        
        

    def _cron_update_appointments(self):
        _logger.info("Running _cron_update_appointments")
        now = fields.Datetime.now()
        appointments = self.search([
            ('date_appointment', '<=', now),
            ('state', '=', 'draft'),
            '|', 
            ('consultation_created', '=', True),
            ('traitement_created', '=', True)
        ])
        _logger.info(f"Found {len(appointments)} appointments to process")
        for appointment in appointments:
            consultation = appointment.consultation_id
            traitement = appointment.traitement_id
            
            if consultation and consultation.statut == 'brouillon':
                consultation.write({'statut': 'en_cour'})
                #consultation.create_historique()
                appointment.state = 'confirmed'
                _logger.info(f"Updated consultation {consultation.id} and appointment {appointment.id}")

            if traitement and traitement.statut == 'brouillon':
                traitement.write({'statut': 'en_cour'})
                appointment.state = 'confirmed'
                _logger.info(f"Updated treatment {traitement.id} and appointment {appointment.id}")

    def action_confirm(self):
        self.state = 'confirmed'

    def action_done(self):
        self.state = 'done'
        

    def action_cancel(self):
     for appointment in self:
        if appointment.type_appointment == "consultation":
            consultation = self.env['consultation'].search([
                ('id_pat', '=', appointment.id_pat.id), 
                ('date', '=', appointment.date_appointment)
            ])
            if consultation:
                consultation.write({'statut': 'cancelled'})
                
        elif appointment.type_appointment == "traitement":
            treatment = self.env['traitement'].search([
                ('id_pat', '=', appointment.id_pat.id), 
                ('date_traitement', '=', appointment.date_appointment)
            ])
            if treatment:
                treatment.write({'statut': 'cancelled'})
                
     self.write({'state': 'canceled'})

    