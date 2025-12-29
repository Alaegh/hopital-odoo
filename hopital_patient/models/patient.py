from odoo import api, fields, models



class patient(models.Model):
    _inherit = ['mail.model']
    _name = 'patient'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='fullname'

    nom_pat= fields.Char(string='Nom Patient')
    prenom_pat= fields.Char(string='Prenom Patient')
    fullname= fields.Char(compute='get_fullname')
    

    sexe=fields.Selection([
     ('homme','homme'),
     ('femme','femme')
    ])
    date_entree=fields.Datetime(string="Date Entrée")
    type_maladie = fields.Selection([
    ('cardio', 'Cardiovasculaire'),
    ('respiratoire', 'Respiratoire'),
    ('neuro', 'Neurologique'),
    ('digestive', 'Digestive'),
    ('endocrinienne', 'Endocrinienne'),
    ('dermatologique', 'Dermatologique'),
    ('musculosquelettique', 'Musculosquelettique'),
    ('oncologique', 'Oncologique'),
    ('infectieuse', 'Infectieuse'),
    ('psychologique', 'Psychologique'),
    ('genitourinaire', 'Génito-urinaire'),
    ('hematologique', 'Hématologique'),
    ('immunologique', 'Immunologique'),
    ('ophtalmologique', 'Ophtalmologique'),
    ('otorhinolaryngologique', 'Oto-rhino-laryngologique'),
    ('rhumatologique', 'Rhumatologique'),
    ('gastroenterologique', 'Gastro-entérologique'),
    ('urologique', 'Urologique'),
    ('gynecologique', 'Gynécologique'),
    ('pneumologique', 'Pneumologique'),
    ('psychiatrique', 'Psychiatrique'),
    ('allergologique', 'Allergologique'),
    ('nephrologique', 'Néphrologique'),
    ('geriatrie', 'Gériatrie'),
    ('pediatrique', 'Pédiatrique'),
    ('dentaire', 'Dentaire'),
    ('autre', 'Autre'),
    ], string='Type de maladie')

    type_blood=fields.Selection([
        ('A', 'A'),
        ('B', 'B'),
        ('AB', 'AB'),
        ('O', 'O'),
        ('inconnu', 'Inconnu'),
    ], string='Groupe sanguin')
    CIN=fields.Char(string='CIN')
    situation_fami = fields.Selection([
     ('celebataire','celebataire'),
     ('marié','marié'),
     ("divorce","divorcé")

    ],string="situation familliale")
    
    adresse=fields.Char(string='Adresse')
    telephone=fields.Char(string='Telephone')
    ville= fields.Char(string='Ville')
    email=fields.Char(string='Email')
    duree_soignage=fields.Integer(string='Durée Soignage')
    assurance=fields.Char(string='Assurance')
    etat_patient= fields.Selection([
        ('stable', 'Stable'),
        ('critique', 'Critique'),
        ('en_traitement', 'En traitement'),
        ('gueri', 'Guéri'),
        ('decede', 'Décédé'),
        ('autre', 'Autre'),
    ], string='État du patient')   
    # ids_operations=fields.Many2many("operation",string="Les Operations")
    age=fields.Integer(string="Age")
    date_naissance=fields.Date(string="Date Naissance")
    date_sortie=fields.Datetime(string="Date de Sortie")
    
    @api.depends('prenom_pat','nom_pat')
    def  get_fullname(self):  
        for record in self:
            if(record.prenom_pat==False or record.prenom_pat==False) :
             record.fullname=''
           
            else :
             record.fullname = str(record.prenom_pat) + ' ' + str(record.nom_pat)


    @api.model
    def create(self, vals):
     new_patient=super(patient, self).create(vals)
     dossier_patient_obj=self.env['dossierpatient']
     dossier_patient_obj.create({'id_pat': new_patient.id,
     'active':True,})
     return new_patient