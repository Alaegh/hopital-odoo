from odoo import api, fields, models

class line(models.Model):
    _name = 'line'
    _inherit=['mail.thread','mail.activity.mixin']
    

    quantite=fields.Integer()
    id_medicament=fields.Many2one("medicament")
    id_equi=fields.Many2one("equipement_et_materiel")
    id_int=fields.Many2one("interne")
    id_stock=fields.Many2one("stock_quan_emplacement")  


    @api.model
    def create(self, vals):
        record = super(line, self).create(vals)
        if record.quantite == 0:
            record.unlink()
        return record

    def write(self, vals):
        if 'quantite' in vals and vals['quantite'] == 0:
            self.unlink()
        else:
            super(line, self).write(vals) 


