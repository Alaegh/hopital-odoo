from odoo import models, fields, api

class appointment(models.Model):
    _name = 'appointment'
    _description = 'Demande de Rendez-vous des Patients'

    name = fields.Char(string='Référence de Rendez-vous', required=True, copy=False, readonly=True, index=True, default=lambda self: ('New'))
    patient_nom = fields.Char(string='Nom', required=True)
    patient_prenom = fields.Char(string='Prénom', required=True)
    email = fields.Char(string='Email', required=True)
    phone = fields.Char(string='Numéro de Téléphone', required=True)
    contact_preference = fields.Selection([
        ('email', 'Via Email'),
        ('phone', 'Via Téléphone'),
    ], string='Préférence de Contact', required=True)
    medical_department = fields.Selection([
        ('allergic', 'Maladies Allergiques'),
        ('cardiology', 'Cardiologie'),
        ('dermatology', 'Dermatologie'),
        ('ent', 'ORL'),
        ('gastroenterology', 'Gastroentérologie/Hépatologie'),
        ('ophthalmology', 'Centre d\'Oeil'),
        ('infectious', 'Maladies Infectieuses'),
        ('neurology', 'Neurologie'),
        ('oncology', 'Oncologie'),
        ('pediatrics', 'Pédiatrie'),
        ('psychiatry', 'Psychiatrie'),
        ('psychology', 'Psychologie'),
        ('radiology', 'Radiologie'),
        ('urology', 'Urologie'),
    ], string='Département Médical', required=True)
    appointment_date = fields.Datetime(string='Date de Rendez-vous', required=True)
    has_previous_appointment = fields.Boolean(string='A déjà pris un rendez-vous ?', default=False)
    disease_type = fields.Char(string='Type de Maladie', required=True)
    state = fields.Selection([
        ('draft', 'Brouillon'),
        
        ('confirmed', 'Confirmé'),
        ('cancelled', 'Annulé'),
    ], string='Statut', readonly=True, default='draft')

    def action_confirmer(self):
     for rec in self:
            rec.write({'state': 'confirmed'})
            patient = self.env['patient'].search([('nom_pat', '=', rec.patient_nom),('prenom_pat', '=', rec.patient_prenom)])
            if patient:
                return {
                    'type': 'ir.actions.act_window',
                    'name': "appointement",
                    'res_model': 'appointement',
                    'view_mode': 'form',  
                    'target': 'new',
                    'context': {
                        'default_id_pat': patient.id, 
                        'default_date_appointment': rec.appointment_date, 
                        'default_type_appointment' :'consultation',
                        'default_description': rec.disease_type
                    }
                }
            else:
                new_patient = self.env['patient'].create({
                    'nom_pat': rec.patient_nom,
                    'prenom_pat': rec.patient_prenom,
                    'email' : rec.email
                    # Include other relevant fields here
                })
                return {
                    'type': 'ir.actions.act_window',
                    'name': "appointement",
                    'res_model': 'appointement',
                    'view_mode': 'form',  
                    'target': 'new',
                    'context': {
                        'default_id_pat': new_patient.id, 
                        'default_date_appointment': rec.appointment_date, 
                        'default_type_appointment' :'consultation',
                        'default_description': rec.disease_type
                    }
                } 
     
            
            



    def action_ajouter(self):
        for rec in self:
            rec.write({
                'state': 'draft'
            })        
    
    def action_annuler(self):
        for rec in self:
            rec.write({
                'state': 'cancelled'
            }) 