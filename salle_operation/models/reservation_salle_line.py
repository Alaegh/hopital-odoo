from odoo import fields, models, api
from odoo.exceptions import ValidationError

class reservation_salle_line(models.Model):
    _name = 'reservation_salle_line'

    
    salle_id=fields.Many2one('salle')
    reservation_id=fields.Many2one('reservation_salle')
    
    

    salle_confirmed = fields.Boolean(default=False)
    specialite=fields.Selection(related='salle_id.specialite')
    
    def action_confirm_salle(self):
        self.reservation_id.write({'status': 'confirmed'})
        salles_occupees_ids = []

        # if self.id:
        #     domain.append(('id', '!=', self.id))
                
        salle_line = self.env['reservation_salle'].search([
                    ('id', '!=', self.reservation_id.id),
                    ('date_debut', '=', self.reservation_id.date_debut),
                    ('date_fin', '=', self.reservation_id.date_fin),
                    ('salle_id', '=', self.salle_id.id),
                    ('salle_confirmed', '=', True)
                ])
        
        print("dsdddddddddddddddddddddddddddddd")
        print(salle_line)
    
        if salle_line.id!=False :
            raise ValidationError("La salle sélectionnée est déjà réservée pour la période spécifiée.")

        for line in self.reservation_id.salle_reservation_line :
            if line.id != self.id :
                self.reservation_id.salle_reservation_line = [( 2,line.id)]

        self.salle_confirmed=True
        self.reservation_id.salle_confirmed=True
        self.reservation_id.salle_id=self.salle_id.id
        self.reservation_id.id_operation.salle_id=self.salle_id.id
        self.reservation_id.write({'status': 'confirmed'})

        return True
    