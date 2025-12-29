from odoo import api, fields, models
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta

class operation(models.Model):
    _name = 'operation'
    _inherit=['mail.thread','mail.activity.mixin']
    # _rec_name='patient_id'
    

    # patient_id=fields.Many2one('patient', string='Patient')
    doctor_id=fields.Many2one('employe', domain="[('type_employe', '=', 'docteur')]",string='Docteur')
    description=fields.Char(string="Nom d'operation")
    salle_id=fields.Many2one("salle")
    date=fields.Datetime(string='Date')
    procedure=fields.Char(string='Procedure')
    state = fields.Selection([
        ('draft', 'Brouillon'),
        ('planned', 'Planifié'),
        ('in_progress', 'En cours'),
        ('done', 'Terminé'),
        ('cancelled', 'Annulé')
    ], string='État', default='draft')

    notes = fields.Text(string='Notes')
    duration = fields.Integer(string='Durée en heures')

    # id_reservation=fields.One2many("reservation_salle",'id_operation')
    id_pat=fields.Many2one("patient",string="Patient")
    complications = fields.Text(string='Complications')
    status_p=fields.Boolean()
 
    success_rate = fields.Float(string='Taux de réussite (%)')
    reoperation_needed = fields.Boolean(string='Réintervention nécessaire')
    Nom_date=fields.Char(string="Nom et Date operation")
    id_taxes=fields.Many2many('taxes')
    prix_ht=fields.Float(string="PRIX HT")
    prix_ttc=fields.Float(string="PRIX TTC")
    tva=fields.Float(string="Somme TVA")
    status_paiement = fields.Boolean(default=False)
    department_id=fields.Many2one('departement',string='Departement')
    id_dossier=fields.Many2one("dossierpatient")
    equipement_ids=fields.One2many('equipement_line',"operation_id")
    
    class dossierpatient(models.Model):
        _inherit='dossierpatient'
        id_operation_patient = fields.One2many('operation','id_dossier', string='Operations')

    @api.constrains('success_rate','prix_ht')
    def  check_taux_prix(self):
        for record in self:
            if(record.success_rate >100) :
                raise ValidationError(f"  le taux ne peut depasse 100%")

            if(record.prix_ht<0) :
                raise ValidationError(f"  IMPOSSIBLE!!! le prix est inferieur à 0")
            
    @api.onchange('id_taxes','prix_ht')
    def calcul_charge(self):
        for rec in self:
            rec.prix_ttc = rec.prix_ht * (1 + (rec.id_taxes.pourcentage / 100))
            rec.tva= rec.prix_ttc-rec.prix_ht

    
    def action_reservation(self):
        for rec in self:
            if rec.date and rec.duration:
                
                date_fin = rec.date + timedelta(hours=rec.duration)+timedelta(hours=1)
                return {
                    'type': 'ir.actions.act_window',
                    'name': "Reservation",
                    'res_model': 'reservation_salle',
                    'view_mode': 'form',
                    'target': 'current',
                    'context': {
                        'default_id_operation': rec.id,
                        'default_date_debut': rec.date,
                        'default_type_reservation' : 'operation',
                        'default_date_fin': date_fin
                    }
                }
    
    @api.onchange("id_pat")
    def get_doosier_auto(self):
     for rec in self:
        if rec.id_pat:
            dossier_patient = self.env['dossierpatient'].search([('id_pat', '=', rec.id_pat.id)], limit=1)
            print(dossier_patient)
            if dossier_patient:
                rec.id_dossier = dossier_patient.id
            else:
                rec.id_dossier=""
                
    def action_confirm(self):
        self.write({'state': 'planned'})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_done(self):
        self.write({'state': 'done'})

    def _check_quantity(self):
        for rec in self:
            for line in rec.equipement_ids:
                for stock_line in line.equipement_id.stock_ids.id_line:
                    if stock_line.quantite < line.quantity:
                        raise ValidationError(f"IMPOSSIBLE!!! Veuillez recharger le stock {line.equipement_id.nom}")
                    else:
                        stock_line.quantite -= line.quantity
    @api.model
    def create(self, vals):
        record = super(operation, self).create(vals)
        record._check_quantity()
        return record

    def write(self, vals):
        res = super(operation, self).write(vals)
        self._check_quantity()
        return res

              