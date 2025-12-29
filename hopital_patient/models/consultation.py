from odoo import models, fields,api,_
from datetime import timedelta

class Consultation(models.Model):
    
    _name = 'consultation'
    _description = 'Consultation'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name="id_pat"
    
    reference=fields.Char(default="CONS/-",readonly=1)   
    date = fields.Datetime(string='Date')
    raison_consultation = fields.Text(string='Raison de la consultation')
    start_in_progress = fields.Datetime(string='Début de l\'état en cours') 
   
    statut=fields.Selection([
      ("brouillon","Brouillon"),
      ("pret",'Pret'),
      ("en_cour","en cours"),
      ("done","Terminé"),
      ("cancelled","Annulé")

    ],string="Statut de Consultation",default="brouillon")

    prix_consultation = fields.Float(string='Prix de consultation')
   # id_facture = fields.Many2one('factures')
    docteur=fields.Many2one('employe',string="Docteur")   
    id_pat=fields.Many2one("patient",string="Patient")
    id_dossier=fields.Many2one("dossierpatient")
    id_redez_vous=fields.Many2one("appointement")
    medicament_ids=fields.One2many("taritement_medicament_line","consultation_id")
    cons=fields.Char()
    id_taxes=fields.Many2many('taxes')
    prix_ht=fields.Float(string="PRIX HT")
    prix_ttc=fields.Float(string="PRIX TTC")   
    tva=fields.Float(string="Somme TVA")
    status_paiement = fields.Boolean(default=False)
    cons=fields.Char()
    # cons_analyse=fields.One2many('demande_analyse','analyse_id')
    salle=fields.Char()

    #ajouter alae
    has_traitement = fields.Boolean(default=False)
    
    
    #&joutr alae
    def action_confirmer(self):
        for rec in self:
            rec.statut= 'confirmer'  
            rec.create_historique()
    
    def action_view_traitement(self):

        traitement = self.env['traitement'].search([('id_consultation','=',self.id)],limit=1)
        return {
            'type': 'ir.actions.act_window',
            'name': _('Traitement'),
            'view_mode': 'form',
            'res_model': 'traitement',
            'target': 'new',
            'res_id': self.env['traitement'].search([('id_consultation','=',self.id)],limit=1).id,
            'context': {'create': False,'edit': False if traitement.statut=='done' and self.statut=='done' else  True }
        }
       

    def action_traitement(self):


     return {
            'type': 'ir.actions.act_window',
            'name': _('Traitement'),
            'view_mode': 'form',
            'res_model': 'traitement',
            'target': 'new',
            # 'res_id': new_wizard.id,
            'context': {'default_id_consultation': self.id}
            }
    def action_confirmer(self):
        for rec in self:
            rec.statut= 'confirmer'  
            rec.create_historique()
            

    def action_termine(self):
        """Marquer la commande comme terminée."""
        for rec in self:
            rec.statut= 'done'
            if rec.id_pat and rec.id_dossier.statut_dossier=='ouvert':
                rec.id_dossier.write({'consultation_ids': [(4, rec.id)]})  
            rec.create_historique()

    def action_annule(self):
        """Annuler la commande."""
        for rec in self:
            rec.statut= 'cancelled' 
            rec.create_historique()

    
    def action_report(self):
       return self.env.ref('hopital_patient.ordonnance_report').report_action(self)

    @api.model
    def create(self, vals):
      res = super(Consultation, self).create(vals)
      if res.reference == "CONS/-":
        res.reference = self.env['ir.sequence'].next_by_code('consultation_seq')
      res.create_historique()
      return res
    
    @api.depends('statut')
    def create_historique(self):
     for record in self:
            vals = {
                'ref': record.reference,
                'id_pat': record.id_pat.id,
                'docteur': record.docteur.id,
                'date': record.date,
                'date_movement': fields.Datetime.now(),  
                'statut': record.statut,
                 
            }
            self.env['historique_consultation'].sudo().create(vals)
    

    @api.onchange("id_pat")
    def get_doosier_auto(self):
     for rec in self:
        if rec.id_pat:
            dossier_patient = self.env['dossierpatient'].search([('id_pat', '=', rec.id_pat.id)], limit=1)
            if dossier_patient:
                rec.id_dossier = dossier_patient.id
            else:
                rec.id_dossier=""

    @api.depends('date', 'duration')
    def _compute_end_date(self):
        for rec in self:
            if rec.date:
                rec.end_date = rec.date + timedelta(hours=rec.duration)
            else:
                rec.end_date = False

    def write(self, vals):
        if 'statut' in vals:
            if vals['statut'] == 'en_cour':
                vals['start_in_progress'] = fields.Datetime.now()
            super(Consultation, self).write(vals)
            self.create_historique()
        else:
            super(Consultation, self).write(vals)
        return True

    @api.model
    def _cron_update_consultations(self):
        now=fields.Datetime.now()
        threshold_time=now-timedelta(minutes=4)
        consultations=self.search([
            ('statut', '=', 'en_cour'),
            ('start_in_progress', '<=', threshold_time)
        ])
        for consultation in consultations:
            consultation.statut='done'
            
            appointment = self.env['appointement'].search([
                ('id_pat', '=', consultation.id_pat.id),
                ('date_appointment', '=', consultation.date)
            ])
            if appointment:
                appointment.write({'state': 'done'})

    @api.onchange('id_taxes','prix_ht')
    def calcul_charge(self):
        for rec in self:
            rec.prix_ttc = rec.prix_ht * (1 + (rec.id_taxes.pourcentage / 100))
            rec.tva= rec.prix_ttc-rec.prix_ht