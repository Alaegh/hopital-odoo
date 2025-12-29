from odoo import fields, models
from odoo.exceptions import ValidationError
import logging
_logger = logging.getLogger(__name__)

# Ajoutez des logs dans vos méthodes
class ReservationChambreLine(models.Model):
    _name = 'reservation_chambre_line'
    _description = "Ligne de Réservation de Chambre"

    chambre_id = fields.Many2one('chambre')
    # chambre_nom = fields.Char(related='chambre_id.nom_chambre')
    reservation_id_line = fields.Many2one('reservation_chambre')
    status_chambre = fields.Selection(related='chambre_id.status_occupation')
    place_restant = fields.Integer(related='chambre_id.place_restant')
    chambre_confirmed = fields.Boolean(default=False)
    id_dep=fields.Many2one(related='chambre_id.id_dep')
    def action_confirm_salle(self):
        _logger.info("Action Confirm Salle called for reservation %s", self.reservation_id_line.id)

        salle_line = self.env['reservation_chambre'].search([
            ('id', '!=', self.reservation_id_line.id),
            ('date_debut', '=', self.reservation_id_line.date_debut),
            ('date_fin', '=', self.reservation_id_line.date_fin),
            ('chambre_id', '=', self.chambre_id.id),
            ('chambre_confirmed', '=', True)
        ])

        _logger.info("Conflicting reservations found: %s", salle_line)

        if salle_line:
            raise ValidationError("La salle sélectionnée est déjà réservée pour la période spécifiée.")

        for line in self.reservation_id_line.res_chambre_line:
            if line.id != self.id:
                self.reservation_id_line.res_chambre_line = [(2, line.id)]

        self.chambre_confirmed = True
        self.reservation_id_line.chambre_confirmed = True
        self.reservation_id_line.chambre_id = self.chambre_id.id

        self.chambre_id.id_pat = [(4, self.reservation_id_line.patient_id.id)]

        _logger.info("Chambre %s confirmed for reservation %s", self.chambre_id.id, self.reservation_id_line.id)

        return True
