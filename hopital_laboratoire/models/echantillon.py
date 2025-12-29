from odoo import fields , api , models
from datetime import datetime, timedelta
import base64
class Echantillon(models.Model):
    _name = 'echantillon'
    
    type_echantillon = fields.Selection([
        ('sang_total', 'Sang Total'),
        ('serum', 'Sérum'),
        ('plasma', 'Plasma'),
        ('urine_matin', 'Urine du Matin'),
        ('urine_24h', 'Urine sur 24 Heures'),
        ('salive', 'Salive'),
        ('selles', 'Selles'),
        ('lcr', 'Liquide Céphalorachidien'),
        ('liquide_synovial', 'Liquide Synovial'),
        ('liquide_amniotique', 'Liquide Amniotique'),
        ('liquide_pleural', 'Liquide Pleural'),
        ('biopsie', 'Biopsie'),
        ('peau', 'Peau'),
        ('ecouvillon_nasopharynge', 'Écouvillon Nasopharyngé'),
        ('ecouvillon_buccal', 'Écouvillon Buccal'),
        ('secretion_vaginale', 'Sécrétion Vaginale'),
        ('secretion_bronchique', 'Sécrétion Bronchique'),
        ('cheveux', 'Cheveux'),
    ], string='Type d\'Échantillon')
    
    date_prelevement = fields.Datetime()
    status = fields.Char()
    conservation = fields.Char()
    demande_id = fields.Many2one('demande_analyse',readonly=True)
    laboratoire=fields.Many2one('laboratoire',related='demande_id.laboratoire_id')
    etat_SELECTION = [
        ('en_cours', 'En Attend'),
        ('termine', 'Prise')
    ]
    etat_echantillon = fields.Selection(etat_SELECTION, string='État', default='en_cours')
    show_ajouter_button = fields.Boolean(compute='_compute_show_ajouter_button')
    reference_echantillon = fields.Char(readonly=True, default="ECH/-")

    @api.depends('date_prelevement')
    def _compute_show_ajouter_button(self):
        current_datetime = fields.Datetime.now()
        for record in self:
            if record.date_prelevement:
                date_prelevement = fields.Datetime.from_string(record.date_prelevement)
                if date_prelevement.date() == current_datetime.date() or date_prelevement.date() == (current_datetime + timedelta(days=1)).date():
                    record.show_ajouter_button = True
                else:
                    record.show_ajouter_button = False
            else:
                record.show_ajouter_button = False

    # @api.depends('etat_echantillon')
    # def _onchange_etat_echantillon(self):
    #     if self.etat_echantillon == 'termine' and self.reference_echantillon == "ECH/-":
    #         self.reference_echantillon = self.env['ir.sequence'].next_by_code('echantillon_seq') or "ECH/-"

    # @api.model
    # def create(self, vals):
    #     if vals.get('etat_echantillon') == 'termine':
    #         if vals.get('reference_echantillon', "ECH/-") == "ECH/-":
    #             vals['reference_echantillon'] = self.env['ir.sequence'].next_by_code('echantillon_seq') or "ECH/-"
    #     res = super(Echantillon, self).create(vals)
    #     return res

    
    def ajouter_echantillon(self):
         return {
                'type': 'ir.actions.act_window',
                'name': "Echantillon",
                'res_model': 'echantillon',
                'view_mode': 'form',
                'res_id': self.id,  
                'target': 'new',
                
            }
    
    
    def action_confirmer(self):
        self.write({'etat_echantillon': 'termine'}) 
        if self.etat_echantillon == 'termine' and self.reference_echantillon == "ECH/-":
            self.reference_echantillon = self.env['ir.sequence'].next_by_code('echantillon_seq') or "ECH/-"
    
    @api.model
    def send_email(self, recipient_email):
        
        idMailServer = self.env['ir.mail_server'].sudo().search([('name', '=', 'hospital odoo')],limit=1)
        if idMailServer:
            mail_server = idMailServer[0]
            mailfrom    = mail_server.smtp_user
            msg = idMailServer.build_email(mailfrom,recipient_email,"subject","bkhjsgruieyuieriuyody")
            idMailServer.send_email(msg)
    
    def action_sent(self):
        for rec in self:
            rec.status = 'sent'
            self.send_email(self.id_fournisseur.mail) 
            rec.create_movement()
    
    def action_sent(self):
        for rec in self:
            rec.status = 'sent'
            self.send_email(self.id_fournisseur.mail) 
            rec.create_movement()
    @api.model
    def delete_echantillon_records(self):
        current_datetime = fields.Datetime.now()
        threshold_date = current_datetime - timedelta(days=2)
        echantillon_to_delete = self.search([
            ('date_prelevement', '<', threshold_date),
            ('etat_echantillon', '!=', 'termine')
        ])
        echantillon_to_delete.unlink()