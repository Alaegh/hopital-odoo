from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Paiement(models.Model):
    _name = 'paiement'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    date_paie = fields.Datetime(string='Date de Paiement', compute='_compute_date_creation', store=True,readonly=True)
    montant = fields.Float()
    methode_paie = fields.Char()
    num_transaction = fields.Integer()
    etat_SELECTION = [
        ('en_cours', 'En Cours'),
        ('confirmer', 'Confirmé'),
    ]
    
    status_check = fields.Selection(etat_SELECTION, string='État de Paiement', default='en_cours')
    patient_id = fields.Many2one('patient', string='Patient')
    facture_id = fields.Many2one('factures', string='Facture')
    payment_method = fields.Selection([('bank_transfer', 'Virement bancaire'),
                                       ('cheque', 'Chèque'),
                                       ('cash', 'Espèces')],
                                      string='Méthode de paiement')
    reference_paiement = fields.Char()
    reference = fields.Char(readonly=True, default="PAI/-")
    month = fields.Char(string='Month', compute='_compute_month', store=True)

    @api.depends('date_paie')
    def _compute_month(self):
        for record in self:
            if record.date_paie:
                record.month = record.date_paie.strftime('%B')
            else:
                record.month = ''
    

    @api.model
    def create(self, vals):
        if vals.get('reference', "PAIE/-") == "PAIE/-":
            vals['reference'] = self.env['ir.sequence'].next_by_code('paiement_seq')
        res = super(Paiement, self).create(vals)
        return res

    @api.depends('create_date')
    def _compute_date_creation(self):
        for record in self:
            record.date_paie = record.create_date

    def action_encours(self):
        for rec in self:
            rec.status_check = 'en_cours'

    def action_confirmer(self):
        for rec in self:
            rec.status_check = 'confirmer'
            rec.create_entree()

    @api.constrains('montant')
    def check_montant(self):
        for rec in self:
            if rec.montant > rec.facture_id.total or rec.montant < 0:
                raise ValidationError("Montant supérieur au total à payer")

    def create_entree(self):
        for record in self:
            if record.status_check == 'confirmer':
                for rec in record.facture_id.facture_operation_ids:
                    if rec.status_paiement==True:
                        self.env['entree'].sudo().create({
                            'departement_id': rec.department_id.id,
                            'date': record.date_paie,
                            'montant': rec.prix_ttc,
                            'motif': 'operation',
                        })
                
                                        
                print("'entree' record created successfully.")  # Debugging line
