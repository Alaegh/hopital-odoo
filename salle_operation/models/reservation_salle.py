from odoo import fields, models, api
from odoo.exceptions import ValidationError

class ReservationSalle(models.Model):
    _name = 'reservation_salle'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    motif = fields.Char(string="Motif" ,required=True)
    date_debut = fields.Datetime(string="Date de Début")
    date_fin = fields.Datetime(string="Date de Fin")
    salle_id = fields.Many2one("salle", string="Salle")
    status = fields.Selection([
        ('draft', 'Brouillon'),
        ('confirmed', 'Confirmé'),
        ('canceled', 'Annulé')
    ], string="Statut", default='draft')
    # id_reservation = fields.Many2one("reservation", string="Réservation")
    type_reservation = fields.Selection([
        ('traitement', 'Traitement'),
        
        ('operation', 'Operation')
    ], string="Type Reservation")
    id_operation = fields.Many2one("operation", string="Opération")
    id_traitement = fields.Many2one("traitement",string="Traitement")
    # salle_reservation = fields.Many2many('salle','reservation_id',string="Salles Réservées", readonly=False)
    salle_reservation_line = fields.One2many('reservation_salle_line', 'reservation_id')
    # reservation_line_id=fields.One2many('reservation_line','reservation_ids')
    
    specialite = fields.Selection([
        ('urgence', 'Urgence'),
        ('chirurgie', 'Chirurgie'),
        ('consultation', 'Consultation'),
        ('radiologie', 'Radiologie'),
        ('reception', 'Reception'),
        ('maternite', 'Maternité'),
        ('pédiatrie', 'Pédiatrie'),
        ('cardiologie', 'Cardiologie'),
        ('soins intensifs', 'Soins intensifs'),
        ('pneumologie', 'Pneumologie'),
        ('rhumatologie', 'Rhumatologie'),
        ('physiothérapie', 'Physiothérapie'),
        ('nutrition', 'Nutrition'),
        ('pharmacie', 'Pharmacie'),
        ('biologie médicale', 'Biologie médicale'),
        ('anesthésiologie', 'Anesthésiologie'),
        ('recherche clinique', 'Recherche clinique'),
        ('autre', 'Autre')
    ], string='Spécialité Salle')

    etat_conf = [
        ('oui', 'oui'),
        ('non', 'non'),
    ]
    salle_confirmed = fields.Boolean(default=False)
    month = fields.Char(string='Month', compute='_compute_month', store=True)

    @api.depends('date_debut')
    def _compute_month(self):
        for record in self:
            if record.date_debut:
                record.month = record.date_debut.strftime('%B')
            else:
                record.month = ''
    

    

    @api.onchange('date_debut', 'date_fin','specialite')
    def _onchange_dates111(self):
        self.salle_reservation_line = [(5, 0, 0)]
        if self.date_debut and self.date_fin:
            if  self.date_debut < self.date_fin:  
                salles_occupees_ids = []
                domain = [
                    ('date_fin', '>', self.date_debut),
                    ('date_debut', '<', self.date_fin)
                ]
                if self.id:
                    domain.append(('id', '!=', self.id))
                
                reservations_conflit = self.env['reservation_salle'].search(domain)
                for reservation in reservations_conflit:
                    for salle_line in reservation.salle_reservation_line:
                        if salle_line.salle_confirmed==True:
                            salles_occupees_ids.append(salle_line.salle_id.id)
                
                if self.specialite:
                 salles_disponibles = self.env['salle'].search([('id', 'not in', salles_occupees_ids),('specialite', '=', self.specialite)])
                #  self.salle_reservation = [(6, 0, salles_disponibles.ids)]

                 self.salle_reservation_line = [(0, 0,{"salle_id":line.id} ) for line in salles_disponibles ]
                else :
                 salles_disponibles = self.env['salle'].search([('id', 'not in', salles_occupees_ids)])
                 self.salle_reservation_line = [(0, 0,{"salle_id":line.id} ) for line in salles_disponibles ]
                
            else:
                raise ValidationError("Date impossible")  
        else:
            self.salle_reservation_line = [(5, 0, 0)]
    
   
                
    
