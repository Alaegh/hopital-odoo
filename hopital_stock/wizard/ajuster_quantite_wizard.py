from odoo import fields, models

class ajuster_quantite_wizard(models.TransientModel):
    _name = 'ajuster_quantite_wizard'

    emplacement_id = fields.Many2one('emplacement', string="Emplacement")
    quantite = fields.Integer(string="Quantité")
    medicament_id = fields.Integer()

    def action_confirmer(self):
        medicament_id = int(self.env.context.get('medicament_id'))
        self.ajouter_quantite(medicament_id)

    def ajouter_quantite(self, medicament_id):
        for rec in self:
            for record in rec.emplacement_id.stock.id_line:
                if medicament_id == record.id_medicament.id:
                    record.quantite += rec.quantite
                    break
            else:
                self.env['line'].create({
                    'id_medicament': medicament_id,
                    'quantite': rec.quantite,
               
                })
