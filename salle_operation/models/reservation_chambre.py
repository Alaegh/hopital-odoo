from odoo import fields, models, api
from odoo.exceptions import ValidationError

class reservation_chambre(models.Model):
    _name = 'reservation_chambre'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Réservation de Chambre"

    

    patient_id = fields.Many2one("dossierpatient", string="Patient", required=True)
    res_chambre_line = fields.One2many('reservation_chambre_line', 'reservation_id_line', string="Réservations de Chambre")
    chambre_id = fields.Many2one("chambre", string="Chambre")
    date_debut = fields.Datetime(string="Date de Début", required=True)
    date_fin = fields.Datetime(string="Date de Fin", required=True)
    status = fields.Selection([
        ('draft', 'Brouillon'),
        ('confirmed', 'Confirmé'),
        ('canceled', 'Annulé')
    ], string="Statut", default='draft')
    nbr_place = fields.Integer()
    chambre_confirmed = fields.Boolean(default=False)
    status_paiement = fields.Boolean(default=False)
    month = fields.Char(string='Month', compute='_compute_month', store=True)
    reference=fields.Char(default="RCH/-",readonly=1) 
    id_dossier=fields.Many2one("dossierpatient")
    status_paiement = fields.Boolean(default=False)
    prix_total = fields.Float(string="Prix Total", compute='_compute_prix_total', store=True)

    # dossier=fields.Many2one("dossierpatient")

    class dossierpatient(models.Model):
        _inherit='dossierpatient'
        id_chambre_patient = fields.One2many('reservation_chambre','id_dossier', string='chambre')
    

    @api.onchange('patient_id')
    def _onchange_patient_id(self):
        if self.patient_id:
            # Recherche le dossier patient correspondant
            dossier = self.env['dossierpatient'].search([('id', '=', self.patient_id.id)], limit=1)
            if dossier:
                self.id_dossier = dossier.id
            else:
                self.id_dossier = False

    @api.model
    def create(self, vals):
      res = super(reservation_chambre, self).create(vals)
      if res.reference == "RCH/-":
        res.reference = self.env['ir.sequence'].next_by_code('reservation_chambre_seq')
      return res
    
    @api.depends('date_debut', 'date_fin', 'res_chambre_line.chambre_id.prix_chambre')
    def _compute_prix_total(self):
        for record in self:
            if record.date_debut and record.date_fin:
                duration = (record.date_fin - record.date_debut).days + 1
                total_price = sum(line.chambre_id.prix_chambre * duration for line in record.res_chambre_line)
                record.prix_total = total_price
            else:
                record.prix_total = 0.0
    @api.depends('date_debut')
    def _compute_month(self):
        for record in self:
            if record.date_debut:
                record.month = record.date_debut.strftime('%B')
            else:
                record.month = ''
                
    @api.onchange('date_debut', 'date_fin', 'nbr_place')
    def _onchange_chambre(self):
        self.res_chambre_line = [(5, 0, 0)]
        if self.date_debut and self.date_fin:
            if self.date_debut < self.date_fin:  
                chambre_occupees_ids = []
                domain = [
                    ('date_fin', '>', self.date_debut),
                    ('date_debut', '<', self.date_fin),
                ]
                if self.id:
                    domain.append(('id', '!=', self.id))
                
                chambre_conflit = self.env['reservation_chambre'].search(domain)
                for reservation_chambre in chambre_conflit:
                    for chambre_line in reservation_chambre.res_chambre_line:
                        if chambre_line.place_restant < self.nbr_place or chambre_line.place_restant==0:
                            chambre_occupees_ids.append(chambre_line.chambre_id.id)
                
                chambre_disponibles = self.env['chambre'].search([('id', 'not in', chambre_occupees_ids)])
                self.res_chambre_line = [(0, 0, {"chambre_id": line.id}) for line in chambre_disponibles]
            else:
                raise ValidationError("La date de début doit être antérieure à la date de fin.")
        else:
            self.res_chambre_line = [(5, 0, 0)]

    def reservation_unlink(self):
     expired_reservations = self.env['reservation_chambre'].search([('date_fin', '<', fields.Datetime.now())])
     for reservation in expired_reservations:
        patient_rooms = self.env['chambre'].search([('id', '=', reservation.chambre_id.id), ('id_pat', '=', reservation.patient_id.id)])
        for room in patient_rooms:
            room.write({'id_pat': [(3, reservation.patient_id.id)]})
     expired_reservations.unlink()
