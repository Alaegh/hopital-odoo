from odoo import api, fields, models

class ligne_commande(models.Model):
    _name = 'ligne_commande'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name=''  
    

    quantite=fields.Integer()
    id_commande=fields.Many2one("commande")
    id_medicament=fields.Many2one("medicament")
    id_equipement=fields.Many2one("equipement_et_materiel")
    montant=fields.Float(compute="get_montant")
    id_emp=fields.Many2one("emplacement",string="Emplacement")
    type_emp=fields.Selection([
        ("medicament","medicament"),
        ("equipement","equipement et materiel"),
    ],related='id_emp.stock.categorie',readonly=1,string="Type emplacement")


    @api.depends("quantite","id_medicament.prix")
    def get_montant(self):
        for rec in self :
            rec.montant=rec.quantite*rec.id_medicament.prix