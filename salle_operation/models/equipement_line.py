from odoo import api, fields, models,_


class equipement_line(models.Model):
    _name = 'equipement_line'
    
    equipement_id = fields.Many2one("equipement_et_materiel", string="Equipement")
    quantity = fields.Integer(string="Quantité")
    emplacement_id = fields.Many2one("emplacement",readonly=False)
    quantite_equipement=fields.Integer(string="quantite Equipement" , compute="changer_quantite")
    id_chambre=fields.Many2one("chambre") 
    type_emp=fields.Selection([
        ("medicament","medicament"),
        ("equipement","equipement et materiel"),
    ],related='emplacement_id.stock.categorie',readonly=1,string="Type emplacement")
    operation_id=fields.Many2one("operation")
    salle_id=fields.Many2one("salle")
    @api.depends("emplacement_id")
    def changer_quantite(self):
     for rec in self:
        if rec.emplacement_id:
            for record in rec.emplacement_id.stock.id_line:
                if rec.equipement_id == record.id_equi:
                    rec.quantite_equipement = record.quantite
                    break
            else:
                rec.quantite_equipement = 0
        else:
            rec.quantite_equipement=0
