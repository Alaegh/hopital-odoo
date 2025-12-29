from odoo import fields, models, api
from odoo.exceptions import ValidationError

class Chambre(models.Model):
    _name = 'chambre'
    _rec_name='nom_chambre'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = "Chambre"

    nom_chambre = fields.Char(string="Nom de Chambre", required=True)
    etage = fields.Integer(string="Étage")
    capacite = fields.Integer(string="Capacité")
    place_restant = fields.Integer(compute='_compute_place_restant')
    status_occupation = fields.Selection([
        ('libre', 'Libre'),
        ('occupee', 'Occupée'),
        ('nettoyage', 'En nettoyage'),
    ], string="Statut d'occupation", default='libre')
    equipement = fields.Char(string="Équipement")
    type_chambre = fields.Selection([
        ('standard', 'Standard'),
        ('semi_privee', 'Semi-privée'),
        ('privee', 'Privée'),
        ('soins_intensifs', 'Soins intensifs'),
        ('maternite', 'Maternité'),
        ('pediatrique', 'Pédiatrique'),
    ], string="Type de chambre")
    prix_chambre = fields.Float(string="Prix de la Chambre")
    id_dep = fields.Many2one("departement", string="Département")
    id_pat = fields.Many2many("dossierpatient", string="Patients")
    reservation_chambre = fields.Many2one('reservation_chambre', string="Réservations")
    equipement_ids=fields.One2many('equipement_line',"id_chambre")
    prix_chambre = fields.Float(string="Prix de la Chambre")

    @api.depends('id_pat')
    def _compute_place_restant(self):
        for chambre in self:
            chambre.place_restant = chambre.capacite - len(chambre.id_pat)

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
        record = super(Chambre, self).create(vals)
        record._check_quantity()
        return record

    def write(self, vals):
        res = super(Chambre, self).write(vals)
        self._check_quantity()
        return res