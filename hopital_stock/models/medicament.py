from odoo import api, fields, models
from odoo.exceptions import AccessError

class Medicament(models.Model):
    _name = 'medicament'
    _inherit = ['mail.thread','mail.activity.mixin']
    _rec_name = 'nom'
    
    ref=fields.Char(string="Référence interne")
    code=fields.Char(string="code à barre")
    
    priority=fields.Selection([
      ('0','urgent'),
      ('1','urgent'),
    ],string="Priority")
    vendu=fields.Boolean(string="Peut être vendu")
    achat=fields.Boolean(string="Peut être acheté")
    image=fields.Char(string="Produit Medicament")
    nom = fields.Char(string="Nom du produit")
    description = fields.Char()
    forme_pharmaceutique = fields.Char() 
    effet_secondaire = fields.Char()
    date_expiration = fields.Date() 
    prix = fields.Float(string="Prix en (DH)")
    fournisseur_id = fields.Many2one('fournisseur', domain="[('type_fournisseur', '=', 'medicament')]")
    stock_dispo = fields.Integer(string=" quantité Disponible",compute="compute_stock_total")  
    note=fields.Text(string=" ")
    responsable=fields.Char(string="Responsable")
    poid=fields.Float(string="Poids")
    volume=fields.Float(string="volume")
    id_emplacement=fields.Many2one("emplacement")
    quantite=fields.Integer()
    id_int=fields.Many2one("livraison")
    stock_ids = fields.One2many('stock_quan_emplacement', 'medicaments_id', string='Stocks',compute='add_stocks_auto',readonly=0)
    
    # @api.model
    # def write(self, vals):
    #     medicament = super(Medicament, self).write(vals)
    #     if vals.get('stock_ids'):
    #         for stock_data in vals['stock_ids']:
    #             if stock_data[0] == 0:
    #                 # Si un nouveau stock est ajouté, associez-le au médicament
    #                 stock_data[2]['medicament_id'] = self.id
    #                 self.env['stock_quan_emplacement'].create(stock_data[2])
    #     return medicament
    

    def open_wizard_ajuster_quantite_wizard(self):

     return {
            "type": "ir.actions.act_window",
            "res_model": "ajuster_quantite_wizard",
            "context": {'medicament_id': self.id},
            "name": "Ajuster medicament",
            'view_mode': 'form',
            'target': 'new',
        }
    
    @api.model
    def add_stocks_auto(self):
      medicaments = self.env['medicament'].search([])
      for medicament in medicaments:
        stocks=self.env['stock_quan_emplacement'].search([('id_line.id_medicament', '=', medicament.id)])
        stock_ids=[(4, stock.id) for stock in stocks]
        medicament.write({'stock_ids': stock_ids})

    @api.depends('stock_ids')
    def compute_stock_total(self):
     for rec in self:
        total_stock = 0
        for stock in rec.stock_ids:
            for line in stock.id_line:
                if rec.id == line.id_medicament.id:
                    total_stock += line.quantite
        rec.stock_dispo = total_stock

    
    


    