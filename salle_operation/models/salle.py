from odoo import api, fields, models
from odoo.exceptions import ValidationError


# class inherit_operation(models.Model):
#     _inherit="operation"

#     salle_id = fields.Many2one('salle',readonly=True)
#     id_reservation=fields.One2many("reservation_salle",'id_operation')
    
class Salle(models.Model):
    _name = 'salle'
    _rec_name='nom'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    class EquipementEtMateriel(models.Model):
     _inherit = 'equipement_et_materiel'
     salle_eq_id=fields.Many2one('salle')
     
    nom = fields.Char(string='Nom de la salle', required=True)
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
    ], string='Spécialité médicale', required=True)
    capacite = fields.Integer(string='Capacité')
    operation_ids = fields.One2many('operation', 'salle_id', string="Salle d'opération")
    disponible = fields.Boolean(string='Disponible', default=True)
    localisation = fields.Many2one('departement',string='Localisation')
    derniere_maintenance = fields.Date(string='Dernière maintenance')
    observations = fields.Text(string='Observations')
    reservation_id = fields.Many2one('reservation_salle', string='Réservation de salle')
    etat_SELECTION = [
        ('libre', 'Libre'),
        ('reserver', 'Reserver'),
    ]
    date_reservation=fields.Date()
    status_resv = fields.Selection(etat_SELECTION, string='Status de reservation', default='libre')
    confirme = fields.Boolean(string='Confirmé')
    equipement_ids=fields.One2many('equipement_line',"salle_id")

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
        record = super(Salle, self).create(vals)
        record._check_quantity()
        return record

    def write(self, vals):
        res = super(Salle, self).write(vals)
        self._check_quantity()
        return res

    
    

    

    
    

    # salle=fields.One2many('reservation_line','salle_ids')
    
    # def action_confirm_salle(self):
    #     for salle in self:
    #         # Rechercher les réservations pour la salle
    #         reservations = self.env['reservation_salle'].search([('salle_reservation', 'in', salle.ids)])
    #         for reservation in reservations:
    #             reservation.write({'salle_reservation': [(6, 0, [salle.id])]})
    #             if reservation.id_operation:
    #                 reservation.id_operation.salle_id = salle.id
        
    
    

                       
               
 