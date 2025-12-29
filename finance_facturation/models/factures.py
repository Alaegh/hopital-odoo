from odoo import models, fields, api
import logging
from odoo.exceptions import ValidationError


_logger = logging.getLogger(__name__)

class factures(models.Model):
    _name = 'factures'
    _rec_name = 'reference_fact'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    

     
          


    date = fields.Datetime(string='Date de création',compute='_compute_date_creation',readonly=False)
    periode = fields.Char(string='Période')
    autre_charge = fields.Float(string='Autre Charge')
    mutuelle = fields.Char(string='Mutuelle')
    tva = fields.Float()
    date_paiement = fields.Datetime(string='Date de Paiement')
    mt_facture = fields.Float(string="Montant Facture",compute='total_facture')
    mt_paid = fields.Float(string="Montant Payé", compute='montant_paid')
    mt_ht = fields.Float(string="Montant HT", compute='total_ht')
    mt_tva = fields.Float(string="Somme TVA", compute='total_tva')
    total = fields.Float(string="Total a Payer", compute='montant_paid')
    paiement = fields.One2many('paiement', 'facture_id',string='Paiement reference')
    facture_conusltation_ids=fields.One2many('consultation','facture_id')
    patient_id=fields.Many2one('patient')
    facture_patient_ids=fields.Many2one('dossierpatient')
    facture_operation_ids = fields.One2many('operation','facture_id',string='Operations')
    facture_chambre_ids = fields.One2many('reservation_chambre','facture_id',string='Chambre')

    facture_traitement_ids=fields.One2many('traitement','facture_id',string='Traitement')
    facture_analyse_ids=fields.One2many('test_analyse','facture_id')
    # chambre_ids=fields.Many2many('chambre')
    reference_fact = fields.Char(readonly=True, default="FACT/-")
    month = fields.Char(string='Month', compute='_compute_month', store=True)

    


    @api.depends('date')
    def _compute_month(self):
        for record in self:
            if record.date:
                record.month = record.date.strftime('%B')
            else:
                record.month = ''
    @api.model
    def create(self, vals):
        if vals.get('reference_fact', "FACT/-") == "FACT/-":
            vals['reference_fact'] = self.env['ir.sequence'].next_by_code('factures_seq') or "FACT/-"
        res = super(factures, self).create(vals)
        return res    
    status = fields.Selection([
        ('paid', 'Payé'),
        ('unpaid', 'Non Payé'),
        ('partielle', 'Partielle'),
        ('annule', 'Annulé')
    ], default='unpaid', compute='status_change')
    
    def _compute_date_creation(self):
        for record in self:
            record.date = record.create_date
    
    @api.onchange("patient_id")
    def get_dossier_auto(self):
        for rec in self:
            if rec.patient_id:
                dossier_patient = self.env['dossierpatient'].search([('id_pat', '=', rec.patient_id.id)], limit=1)
                if dossier_patient:
                    rec.facture_patient_ids = dossier_patient.id
                else:
                    rec.facture_patient_ids=""

    @api.depends('status')
    def action_paid(self):
        if self.status != 'paid':
            return {
                'type': 'ir.actions.act_window',
                'name': "Paiement",
                'res_model': 'paiement',
                'view_mode': 'form',  
                'target': 'current',
                'context': {'default_facture_id': self.id, 'default_montant': self.total, 'default_patient_id': self.patient_id.id}
            }
        else:
            raise ValidationError("La facture est déjà payée, vous ne pouvez pas effectuer de paiement.")

    def action_unpaid(self):
        for rec in self:
            rec.write({
                'status': 'unpaid'
            })

    def action_annule(self):
        for rec in self:
            rec.write({
                'status': 'annule'
            })

    @api.depends('paiement.montant', 'mt_facture', 'paiement.patient_id', 'paiement.facture_id')
    def montant_paid(self):
     print("executeeeeeeeeeeeeer")
     for rec in self:
        
            total_paid = sum(payment.montant for payment in rec.paiement if payment.status_check == 'confirmer' and payment.facture_id.id == rec.id)
            rec.mt_paid = total_paid
            
            rec.total = rec.mt_facture - total_paid
            



    @api.depends('status')      
    def update_operations_status(self):
        print("tessst")
        for record in self:
            if record.status == 'paid':
                operations = self.env['operation'].search([('id', 'in', record.facture_operation_ids.ids)])
                operations.write({'status_paiement': True})

                consultations = self.env['consultation'].search([('id', 'in', record.facture_conusltation_ids.ids)])
                consultations.write({'status_paiement': True})
                
                chambres = self.env['reservation_chambre'].search([('id', 'in', record.facture_chambre_ids.ids)])
                chambres.write({'status_paiement': True})

                analyse = self.env['test_analyse'].search([('id', 'in', record.facture_analyse_ids.ids)])
                analyse.write({'status_paiement': True})

                traitement = self.env['traitement'].search([('id', 'in', record.facture_traitement_ids.ids)])
                traitement.write({'status_paiement': True})

    @api.depends('mt_paid', 'mt_facture', 'facture_patient_ids', 'paiement.status_check')
    def status_change(self):
     for rec in self:
        status = 'unpaid'  # Default status
        for paiement_rec in rec.paiement:
            if paiement_rec.status_check == 'confirmer':
                if rec.mt_paid == rec.mt_facture and (rec.mt_paid and rec.mt_facture) != 0:
                    status = 'paid'
                elif rec.mt_paid > 0 and rec.mt_paid < rec.mt_facture:
                    status = 'partielle'
                break  # No need to check other paiement records if one is confirmed
        rec.status = status
        rec.update_operations_status()
  

    @api.onchange('facture_patient_ids')
    def compute_related_records(self):
        for record in self:
            if record.facture_patient_ids:
                patient_f = record.facture_patient_ids
                record.facture_operation_ids = patient_f.id_operation_patient.filtered(lambda line: not line.status_paiement and not line.facture_id)
                record.facture_conusltation_ids= patient_f.id_conusltation_patient.filtered(lambda line: not line.status_paiement and not line.facture_id)
                record.facture_traitement_ids= patient_f.id_traitement_patient.filtered(lambda line: not line.status_paiement and not line.facture_id)
                record.facture_analyse_ids= patient_f.id_test_analyse.filtered(lambda line: not line.status_paiement and not line.facture_id)
                record.facture_chambre_ids= patient_f.id_chambre_patient.filtered(lambda line: not line.status_paiement and not line.facture_id)
            
            
    

    # @api.onchange('facture_patient_ids','status')
    # def compute_related_records(self):
    #  print("teeeest")
    #  for record in self:
    #     if record.facture_patient_ids :
    #          patient_f = record.facture_patient_ids
    #          domain=[]
    #          if record.id:
    #            domain.append(('id', '!=', record.id))
    #          all_operations = self.env['factures'].search(domain).mapped('facture_operation_ids').ids

    #     # Conserver les opérations déjà associées à la facture en cours
    #          existing_operations = record.facture_operation_ids
     
    #          # Rechercher les opérations non payées du patient et non déjà dans all_operations
    #          filtered_operations = self.env['patient'].search([
    #              ('id', '=', patient_f.id),
    #              ('id_operation_patient.status_paiement', '=', False)
    #          ]).mapped('id_operation_patient').filtered(
    #              lambda op: op.id not in all_operations
    #          )
     
    #          # Assigner les opérations filtrées à la facture en cours
    #          record.facture_operation_ids = existing_operations | filtered_operations
    #         #  record.facture_conusltation_ids = patient_f.id_conusltation_patient
             
    #         #  record.facture_traitement_ids = patient_f.id_traitement_patient
    #         #  record.chambre_ids = patient_f.id_chambre_patient
        
            
        # if record.status == 'paid':
        #     # Rechercher toutes les opérations associées à la facture
        #     operations = self.env['operation'].search([('id', 'in', record.facture_operation_ids.ids)])
        #     # Mettre à jour le champ status_paiement pour toutes les opérations
        #     operations.write({'status_paiement': True})


    @api.depends('status')
    def paiement_fait(self):
     print("sssssssssssssssssssssssssssssss")
     for rec in self:
        if rec.status == 'paid':
            for operation in rec.facture_operation_ids:
                operation.status_paiement = True

    @api.depends('facture_conusltation_ids.prix_ttc', 'facture_operation_ids.prix_ttc','facture_chambre_ids.prix_total','facture_analyse_ids.prix_analyse','facture_traitement_ids.prix_traitement' ,'autre_charge')
    def total_facture(self):
     for rec in self:
        total_consultation = sum(consultation.prix_ttc for consultation in rec.facture_conusltation_ids)
        total_operation = sum(operation.prix_ttc for operation in rec.facture_operation_ids)
        total_chambre = sum(chambre.prix_total for chambre in rec.facture_chambre_ids)
        total_analyse = sum(analyse.prix_analyse for analyse in rec.facture_analyse_ids)
        total_traitement = sum(traitement.prix_traitement for traitement in rec.facture_traitement_ids) 

        # total_chambre = sum(chambre.prix_chambre for chambre in rec.chambre_ids)

        rec.mt_facture = total_consultation + total_operation + total_chambre +total_analyse+total_traitement+rec.autre_charge

        # Mettez à jour le statut de paiement des consultations, des opérations et des chambres
        status_paiement = rec.status == 'paid'
        rec.facture_conusltation_ids.write({'status_paiement': status_paiement})
        rec.facture_operation_ids.write({'status_paiement': status_paiement})
        # rec.chambre_ids.write({'status_paiement': status_paiement})


    @api.depends('facture_conusltation_ids.tva','facture_operation_ids.tva')
    def total_tva(self):
        for rec in self:
             total_consultation = sum(consultation.tva for consultation in rec.facture_conusltation_ids)
             total_operation = sum(operation.tva for operation in rec.facture_operation_ids)   
           
             rec.mt_tva=total_consultation+total_operation
             
        
    @api.depends('facture_conusltation_ids.prix_ht','facture_operation_ids.prix_ht')
    def total_ht(self):
        for rec in self:
              
             total_consultation_ht = sum(consultation.prix_ht for consultation in rec.facture_conusltation_ids)
             total_operation_ht = sum(operation.prix_ht for operation in rec.facture_operation_ids)
             total_chambre = sum(chambre.prix_total for chambre in rec.facture_chambre_ids)
             total_analyse = sum(analyse.prix_analyse for analyse in rec.facture_analyse_ids)
             total_traitement = sum(traitement.prix_traitement for traitement in rec.facture_traitement_ids)
             
             rec.mt_ht=total_consultation_ht+total_operation_ht + total_traitement +total_analyse +total_chambre
    # @api.depends('status')
    # def paiement_fait(self):
    #  for rec in self:
    #     if rec.status == 'paid':
    #         for operation in rec.facture_operation_ids:
    #             operation.status_paiement = True
    #     else:
    #         for operation in rec.facture_operation_ids:
    #             operation.status_paiement = False

class operation(models.Model):
 _inherit = 'operation'
 facture_id = fields.Many2one('factures', string='Facture')

class Consultation(models.Model):
 _inherit = 'consultation'
 facture_id = fields.Many2one('factures', string='Facture')

class Traitement(models.Model):
 _inherit = 'traitement'
 facture_id = fields.Many2one('factures', string='Facture')   

class test_analyse(models.Model):
 _inherit = 'test_analyse'
 facture_id = fields.Many2one('factures', string='Facture') 

class Chambre(models.Model):
 _inherit = 'reservation_chambre' 
 facture_id = fields.Many2one('factures', string='Facture')