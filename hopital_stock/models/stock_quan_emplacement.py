from odoo import api, fields, models
from odoo.exceptions import ValidationError

class stock_quan_emplacement(models.Model):
    _name = 'stock_quan_emplacement'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='nom_stock'

    nom_stock=fields.Char(string="Nom stock")
    categorie=fields.Selection([
        ("medicament","medicament"),
        ("equipement","equipement et materiel"),
    ])
    id_line=fields.One2many("line","id_stock")
    description=fields.Char(string="Description")
    note=fields.Text(string=" ")
    medicaments_id=fields.Many2one('medicament')



    
    @api.constrains("id_line")
    def check_quantite_et_sommer(self):
        for rec in self:
         if rec.categorie=="medicament":
            medicament_quantities = {}
            for record in rec.id_line:
               medicament_id = record.id_medicament.id
               quantity = record.quantite
               if medicament_id in medicament_quantities:
                   medicament_quantities[medicament_id] += quantity
               else:
                   medicament_quantities[medicament_id] = quantity
        
            for medicament_id, quantity in medicament_quantities.items():
               lines = rec.id_line.filtered(lambda r: r.id_medicament.id == medicament_id)
               if len(lines) > 1:
                   total_quantity = sum(lines.mapped('quantite'))
                   lines[0].write({'quantite': total_quantity})
                   (lines - lines[0]).unlink()

               medicament = self.env['medicament'].browse(medicament_id)
               total_quantity = medicament_quantities[medicament_id]
              
         elif rec.categorie=="equipement":
               equipement_quantities = {}
               for record in rec.id_line:
                 equipement_id = record.id_equi.id
                 quantity = record.quantite
                 if equipement_id in equipement_quantities:
                     equipement_quantities[equipement_id] += quantity
                 else:
                     equipement_quantities[equipement_id] = quantity
        
               for equipement_id, quantity in equipement_quantities.items():
                  lines = rec.id_line.filtered(lambda r: r.id_equi.id == equipement_id)
                  if len(lines) > 1:
                     total_quantity = sum(lines.mapped('quantite'))
                     lines[0].write({'quantite': total_quantity})
                     (lines - lines[0]).unlink()

                  equipement=self.env['equipement_et_materiel'].browse(equipement_id)
                  total_quantity = equipement_quantities[equipement_id]


    
    
    # @api.constrains("id_line")
    # def check_quantite_total(self):
    #  for rec in self:
    #     if rec.categorie == "medicament":
    #         medicament_quantities = {}
    #         for stock_emplacement in self.env['stock_quan_emplacement'].search([]):
    #             for line in stock_emplacement.id_line:
    #              if stock_emplacement.categorie=="medicament":         
    #                  medicament_id = line.id_medicament.id
    #                  quantity = line.quantite
    #                  if medicament_id in medicament_quantities:
    #                      medicament_quantities[medicament_id] += quantity
    #                  else:
    #                      medicament_quantities[medicament_id] = quantity

    #         for medicament_id, quantity in medicament_quantities.items():
    #             medicament = self.env['medicament'].browse(medicament_id)
    #             if quantity > medicament.stock_dispo:
    #                 raise ValidationError(f"La somme des quantités de {medicament.nom} dans tous les stocks dépasse la quantité disponible en stock.")


    # @api.constrains("id_line")
    # def check_equi(self):
    #  for rec in self:
    #     if rec.categorie == "equipement":
    #         equipement_quantities = {}
    #         for stock_emplacement in self.env['stock_quan_emplacement'].search([]):
    #          if stock_emplacement.categorie=="equipement":
    #              for line in stock_emplacement.id_line:
    #                 equipement_id = line.id_equi.id
    #                 quantity = line.quantite
    #                 if equipement_id in equipement_quantities:
    #                     equipement_quantities[equipement_id] += quantity
    #                 else:
    #                     equipement_quantities[equipement_id] = quantity

    #         for equipement_id, quantity in equipement_quantities.items():
    #             equipement = self.env['equipement_et_materiel'].browse(equipement_id)
    #             if quantity > equipement.stock_dispo:
    #                 raise ValidationError(f"La somme des quantités de {equipement.nom_equipement} dans tous les stocks dépasse la quantité disponible en stock.")
    
    

                 
                  
