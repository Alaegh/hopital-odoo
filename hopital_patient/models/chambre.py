from odoo import api, fields, models

class chambre(models.Model):
    _name = 'chambre'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='fullname'
     

    numero_chambre=fields.Integer()
    fullname= fields.Char(compute='get_fullname')
    etage= fields.Integer()
    capacite=fields.Integer()
    status_occupation = fields.Selection([
        ('libre', 'Libre'),
        ('occupee', 'Occupée'),
        ('nettoyage', 'En nettoyage'),
    ], string='Statut d\'occupation')
    equipement=fields.Char()
    type_chambre = fields.Selection([
        ('standard', 'Standard'),
        ('semi_privee', 'Semi-privée'),
        ('privee', 'Privée'),
        ('soins_intensifs', 'Soins intensifs'),
        ('maternite', 'Maternité'),
        ('pediatrique', 'Pédiatrique'),
    ], string='Type de chambre')
    prix_chambre=fields.Float()
    id_pat= fields.One2many("patient","id_chambre",string="Patient")
    #id_dep = fields.Many2one("departement",string="Departement")
    #id_factc=fields.Many2one("factures")

    @api.depends('id_pat.nom_pat','id_pat.prenom_pat')
    def  get_fullname(self):
        for record in self:
            if(record.id_pat.nom_pat==False or record.id_pat.prenom_pat==False) :
             record.fullname=''
           
            else :
             record.fullname = str(record.id_pat.prenom_pat) + ' ' + str(record.id_pat.nom_pat)
