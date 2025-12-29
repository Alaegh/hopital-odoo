from odoo import api, fields, models,_

class taritement_medicament_line(models.Model):
    _name = 'taritement_medicament_line'
    
    medicament_id = fields.Many2one("medicament", string="Médicament")
    quantity = fields.Integer(string="Quantité")
    traitement_id = fields.Many2one("traitement", string="Traitement")
    emplacement_id = fields.Many2one("emplacement",readonly=False)
    quantite_medicament=fields.Integer(string="quantite Medicament" , compute="changer_quantite")
    consultation_id=fields.Many2one("consultation")
    upload_id=fields.Many2one('acheter_medicament')
    # @api.onchange('medicament_id', 'quantity')
    # def onchange_quantity(self):
    #     if self.medicament_id and self.quantity:
    #         for record in self.emplacement_id.stock.id_line:
    #             if record.id_medicament.id == self.medicament_id.id:
    #                 if record.quantite < self.quantity:
    #                     raise ValidationError(f"IMPOSSIBLE!!! Veuillez recharger le stock {self.medicament_id.nom}")
    #                 elif record.quantite < 20:
    #                     warning = {
    #                         'title': _("WARNING!!! Le stock est faible"),
    #                         'message': "Le stock du médicament est inférieur à 20. Veuillez recharger le stock."
    #                     }
    #                     record.quantite -= self.quantity
    #                     return {'warning': warning}
    #                 else:
    #                     record.quantite -= self.quantity
    #                     return

    # @api.depends('medicament_id', 'quantity')
    # def _compute_emplacement(self):
    #  for rec in self:
    #     if rec.medicament_id and rec.quantity:
    #         emplacements = self.env['emplacement'].search([('stock.id_line.id_medicament', '=', rec.medicament_id.ids)])
    #         for emplacement in emplacements:
    #             for line in emplacement.stock.id_line:
    #                 if line.quantite >= rec.quantity:
    #                     rec.emplacement_id = emplacement
    #                     return
    #         # Si aucun emplacement n'est trouvé, affectez False à emplacement_id
    #         rec.emplacement_id = False
    #         break
    #     else:
    #         rec.emplacement_id = False
    #         break


    @api.depends("emplacement_id")
    def changer_quantite(self):
     for rec in self:
        if rec.emplacement_id:
            for record in rec.emplacement_id.stock.id_line:
                if rec.medicament_id == record.id_medicament:
                    rec.quantite_medicament = record.quantite
                    break
            else:
                rec.quantite_medicament = 0
        else:
            rec.quantite_medicament = 0