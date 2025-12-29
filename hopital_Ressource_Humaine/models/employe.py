from odoo import api, fields, models
from odoo.exceptions import ValidationError

class employe(models.Model):
    _name = 'employe'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='fullname'

    nom_personne= fields.Char(string="Nom")
    prenom_personne= fields.Char(string="Prenom")
    fullname=fields.Char(compute='get_fullname')
    adresse= fields.Char(string="Adresse")
    sexe=fields.Selection([
     ('homme','homme'),
     ('femme','femme'),
    ],string="Sexe")
    type_employe=fields.Selection([
     ('docteur','docteur'),
     ('infermier','infermier'),
     ('ouvrier','ouvrier'),
     ('receptioniste','receptioniste'),
     ('technicien','technicien')

     

    ],string="Type Employe")
    date_embauche=fields.Date(string="Date d'embauche")
    ville= fields.Char(string="Ville")  
    telephone=fields.Char(string="Telephone")
    email=fields.Char(String="Email")
    image=fields.Binary(string='Image')
    diplome =fields.Char(string="Diplome")
    specialite =fields.Char(string="Specialité")
    experience =fields.Char(string="Experience")
    fonction =fields.Char(string="Fonction")
    num_licence =fields.Char(string="Num Licence")  
    lieu_formation =fields.Char(string="Lieu de Formation")
    annee_graduation = fields.Date(string="Date de graduation")
    horaire_dispo = fields.Char(string="Horaire Disponible") 
    id_dep= fields.Many2one("departement",string="Département")

    @api.depends('prenom_personne','nom_personne')
    def  get_fullname(self):
        for record in self:
            if(record.nom_personne==False or record.prenom_personne==False) :
             record.fullname=''
           
            else :
             record.fullname = str(record.type_employe)+': '+ str(record.prenom_personne) + ' ' + str(record.nom_personne)


    @api.constrains('salaire')
    def  check_salaire(self):
        for record in self:
            if(record.salaire < 0) :
                raise ValidationError(f"le salaire ne peut pas étre négatif")  

          
    def add_employe_dep(self):
        for rec in self:
            if rec.id_dep:
             rec.id_dep.write({'ids_employes': [(4, rec.id)]})

    @api.model
    def create(self, vals):
        res = super(employe, self).create(vals)
        res.add_fonction()
        return res

    def add_fonction(self):
        Fonction = self.env['fonction'].sudo()
        for rec in self:
            if rec.fonction:
                Fonction.create({
                    'id_emp': rec.id,
                    'fonction': rec.fonction,
                })