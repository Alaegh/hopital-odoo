from odoo import api, fields, models
from odoo.exceptions import ValidationError

class interne(models.Model):
    _name = 'interne'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='ref'
    
    priority=fields.Selection([
      ('0','urgent'),
      ('1','urgent'),
    ],string="Priority")
    ref=fields.Char(default="LIV/INT-",string="Reference",readonly=1)
    date=fields.Datetime(string="Date")
    emplacement_source=fields.Many2one("emplacement",string="Emplacement Source")
    emplacement_dest=fields.Many2one("emplacement",string="Emplacement Destination")
    
    type_produit=fields.Selection([
        ('medicament','medicament'),
        ('equipement_materiel','equipement et materiel'),
    ])
    ids_internal = fields.One2many("line", "id_int")
    quantite=fields.Integer()
    statut=fields.Selection([
      ('draft', 'Brouillon'),
      ('done', 'Terminé'),

    ],string="Statut ",default='draft')
    
    def action_termine(self):
     for rec in self:
        if rec.type_produit == "medicament":
            for record in rec.ids_internal:
                found = False
                for line in rec.emplacement_dest.stock.id_line:
                    if line.id_medicament.id == record.id_medicament.id:
                        found = True
                        break

                if not found:
                    rec.add_line_interne()
                    break
                else:
                  rec.add_interne()
                  break
                
            rec.statut = "done"
            rec.check_quantite()
            rec.delete_zero()
            rec.create_movement()
        
        elif rec.type_produit == "equipement_materiel":
            for record in rec.ids_internal:
                found = False
                for line in rec.emplacement_dest.stock.id_line:
                    if line.id_equi.id == record.id_equi.id:
                        found = True
                        break

                if not found:
                    rec.add_line_interne()
                else:
                  rec.add_interne()

            rec.statut = "done"
            rec.check_quantite()
            rec.delete_zero()
            rec.create_movement()


     return True

    @api.depends('statut')
    def create_movement(self):
     for record in self:
        if record.type_produit in ('medicament', 'equipement_materiel'): 
            vals=     {
                'id_mov': record.ref,
                'type_movement': "Interne",
                'type_produit': record.type_produit,
                'date_commande': record.date,
                'date_movement': fields.Datetime.now(), 
                'status': record.statut, 
            } 
            print(vals)
            self.env['mouvement'].sudo().create(vals)
        else:
            raise ValueError("Type de produit invalide pour le mouvement : %s" % record.type_produit)

    
    @api.model_create_single
    def create(self, vals):
      record = super(interne, self).create(vals)
      if record.ref == "LIV/INT-":
        record.ref= self.env['ir.sequence'].next_by_code('interne_seq')
      
      return record
    
    @api.constrains("emplacement_source","emplacement_dest")
    def check_type(self):
      for rec in self :
        if rec.emplacement_source.type_emplacement != "interne" or rec.emplacement_dest.type_emplacement != "interne" :
             raise ValidationError(f"Impossible !!! L'emplacement doit être interne pour effectuer cette opération. Veuillez vérifier le type de chaque emplacement.")

    

    @api.model
    def add_interne(self):
     for rec in self:
        if rec.type_produit == "medicament":
            for record in rec.ids_internal:
                for line_source in rec.emplacement_source.stock.id_line:
                    for line_dest in rec.emplacement_dest.stock.id_line:
                        if (record.id_medicament == line_dest.id_medicament and
                                record.id_medicament == line_source.id_medicament):
                            line_dest.quantite += record.quantite
                            line_source.quantite -= record.quantite
                            
        elif rec.type_produit == "equipement_materiel":
            for record in rec.ids_internal:
                for line_source in rec.emplacement_source.stock.id_line:
                    for line_dest in rec.emplacement_dest.stock.id_line:
                        if (record.id_equi == line_dest.id_equi and
                                record.id_equi == line_source.id_equi):
                            line_dest.quantite += record.quantite
                            line_source.quantite -= record.quantite

     return True

    @api.model
    def add_line_interne(self):
     for rec in self:
         if rec.type_produit == "medicament":
            for record in rec.ids_internal:
                found = False
                for line in rec.emplacement_dest.stock.id_line:
                    if line.id_medicament.id == record.id_medicament.id:
                        found = True
                        break
                if not found:
                    new_line = self.env['line'].create({
                        'id_medicament': record.id_medicament.id,
                        'quantite': record.quantite,
                    })
                    rec.emplacement_dest.stock.id_line += new_line

                # Déduire la quantité de l'emplacement source
                for source_line in rec.emplacement_source.stock.id_line:
                    if source_line.id_medicament.id == record.id_medicament.id:
                        source_line.quantite -= record.quantite
                        break
         elif rec.type_produit == "equipement_materiel":
            for record in rec.ids_internal:
                found = False
                for line in rec.emplacement_dest.stock.id_line:
                    if line.id_equi.id == record.id_equi.id:
                        found = True
                        break
                if not found:
                    new_line = self.env['line'].create({
                        'id_equi': record.id_equi.id,
                        'quantite': record.quantite,
                    })
                    rec.emplacement_dest.stock.id_line += new_line

                # Déduire la quantité de l'emplacement source
                for source_line in rec.emplacement_source.stock.id_line:
                    if source_line.id_equi.id == record.id_equi.id:
                        source_line.quantite -= record.quantite
                        break

         
     return True

    @api.model
    def check_quantite(self):
      self.ensure_one()
      for rec in self:
           for line in rec.emplacement_source.stock.id_line:
              if rec.quantite > line.quantite:
                  raise ValidationError("La quantité à déplacer est supérieure à celle disponible dans l'emplacement source.")

               
    @api.constrains("emplacement_source","emplacement_dest")
    def chek_emp(self):
     for rec in self:
        # Check if the product type is "medicament"
        if rec.emplacement_source==rec.emplacement_dest or rec.emplacement_source.stock.categorie!=rec.emplacement_dest.stock.categorie  :
              raise ValidationError(f"Impossible !!! L'emplacement est invalid ou les catégories de stock sont invalid. Veuillez vérifier chaque emplacement.")
        if rec.type_produit == "medicament":
            found = False
            # Iterate over each internal id
            for record in rec.ids_internal:
                # Iterate over each stock line in the source emplacement
                for line in rec.emplacement_source.stock.id_line:
                    if record.id_medicament == line.id_medicament:
                        found = True
                        break  # No need to continue once found
            if not found:
                # If the medicament does not exist in the source emplacement
                raise ValidationError("Impossible !!! Le médicament n'existe pas dans l'emplacement source")

       
        
    
    def delete_zero(self):
        for rec in self :
            for line in rec.emplacement_source.stock.id_line:
                if line.quantite==0:
                    line.unlink()

   