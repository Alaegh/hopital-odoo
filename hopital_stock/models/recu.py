from odoo import api, fields, models

class recu(models.Model):
    _name = 'recu'
    _rec_name='ref'
    
    priority=fields.Selection([
      ('0','urgent'),
      ('1','urgent'),
    ],string="Priority")
    ref=fields.Char(default="RECU/IN-",string="Reference",readonly=1)
    recevoir=fields.Many2one("entrepot",string="Recevoir de")
    date_prevu=fields.Datetime(string="Date prevu")
    date_effective=fields.Datetime(string="Date effective")
    
    type_produit=fields.Selection([
        ('medicament','medicament'),
        ('equipement_materiel','equipement et materiel'),
    ])
    ids_medicament=fields.Many2many("medicament")
    ids_equi=fields.Many2many("equipement_et_materiel")
    quantite=fields.Integer()


    @api.model
    def create(self, vals):
      res = super(recu, self).create(vals)
      if res.ref == "RECU/IN-":
        res.ref= self.env['ir.sequence'].next_by_code('recu_seq')
      return res