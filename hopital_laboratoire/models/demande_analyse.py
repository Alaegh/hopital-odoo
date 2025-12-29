from odoo import api,fields,models

class demande_analyse(models.Model):
    _name='demande_analyse'
    _rec_name='reference_da'
    datedemande = fields.Datetime(string='Date de Demande', compute='_compute_date_creation', store=True)
    raison = fields.Char(string='Raison')
    consultation_id=fields.Many2one('consultation')
    doctor_id=fields.Many2one('employe',domain="[('type_employe', '=', 'docteur')]",string='Doctor')
    patient_id= fields.Many2one('patient',string='Patient')
    etat_demande = fields.Selection([
        ('0', 'Normal'),
        ('1', 'Urgent')
    ], string='État de la Demande', default='0')
    etat_selection = fields.Selection([
        ('draft','Brouillon'),
        ('annule', 'Annule'),
        ('confirmer', 'Confirmer')
    ], string='État de la Demande', default='draft')
    echantillon_status=fields.Boolean(string='Echantillon demander')
    laboratoire_id=fields.Many2one('laboratoire',string='Laboratoire')
    
    echantillon_id = fields.One2many('echantillon', 'demande_id', string="Échantillons d'analyse",groups='hopital_laboratoire.laboratoire_manager_group')
    # planning = fields.Many2many('planning', string='Planning')
    reference_da = fields.Char(readonly=True, default="DA/-",string='Reference')
    dept_id=fields.Many2one('departemant',string='Departement')
    nom_laboratoire = fields.Char(related='laboratoire_id.nom_laboratoire', string='Nom du Laboratoire', store=True)
    adresse = fields.Char(related='laboratoire_id.adresse', string='Adresse', store=True)
    telephone = fields.Char(related='laboratoire_id.telephone', string='Téléphone', store=True)
    ville = fields.Char(related='laboratoire_id.ville', string='Ville', store=True)
    mail = fields.Char(related='laboratoire_id.mail', string='E-mail', store=True)
    specialite = fields.Char(related='laboratoire_id.specialite', string='Spécialité', store=True)
    equipement_dispo = fields.Char(related='laboratoire_id.equipement_dispo', string='Équipement Disponible', store=True)
    horaire_ouverture = fields.Char(related='laboratoire_id.horaire_ouverture', string='Horaire d\'ouverture', store=True)
    def _compute_date_creation(self):
        for record in self:
            record.datedemande = record.create_date

    @api.model
    def create(self, vals):
        if vals.get('reference_da', "DA/-") == "DA/-":
            vals['reference_da'] = self.env['ir.sequence'].next_by_code('analyse_seq') or "DA/-"
        res = super(demande_analyse, self).create(vals)
        return res  


    def action_confirmer(self):
        for rec in self:
            rec.write({
                'etat_selection': 'confirmer'
            })

            rec.env['test_analyse'].sudo().create({
                'demande_id': rec.id,
                'id_pat' :rec.patient_id.id,
                'laboratoire_id' :rec.laboratoire_id.id,
            })

            for record in rec.echantillon_id:
                rec.env['planning'].sudo().create({
                    'demande_id': rec.id,
                    'type_planning': 'demande',
                    'date_realisation': record.date_prelevement,
                })

            
            recipient_email = 'ghnia.alae2004@gmail.com'  
            rec.send_email(recipient_email)
            if rec.echantillon_id and self.echantillon_id.date_prelevement:
                date=rec.echantillon_id.date_prelevement
                rec.send_email2(date,self.reference_da)



    @api.model
    def send_email(self, recipient_email):
        
        idMailServer = self.env['ir.mail_server'].sudo().search([('name', '=', 'hopital_odoo')],limit=1)
        if idMailServer:
            mail_server = idMailServer[0]
            mailfrom    = mail_server.smtp_user
            msg = idMailServer.build_email(mailfrom,recipient_email,"subject","test")
            idMailServer.send_email(msg)  

    @api.model
    def send_email2(self,rendez_vous,demande):
        idMailServer = self.env['ir.mail_server'].sudo().search([('name', '=', 'hopital_odoo')], limit=1)
        if idMailServer:
            mail_server = idMailServer[0]
            mailfrom = mail_server.smtp_user
            recipient_email = self.patient_id.email
            subject = "Rendez vous"
            body = f"Votre rendez vous d'analyse {demande} est fixe a {rendez_vous}"
            msg = mail_server.build_email(mailfrom, recipient_email, subject, body)
            mail_server.send_email(msg)

    def action_annuler(self):
        for rec in self:
            rec.write({
                'etat_selection': 'annule'
            })  
class consultation(models.Model):
      _inherit = 'consultation'
      demande_analyse_ids=fields.One2many('demande_analyse','consultation_id')
    #  analyse_id= fields.Many2one('consultation')    
class patient(models.Model):
      _inherit = 'patient'
    
class employe(models.Model):
      _inherit='employe'          

    
           