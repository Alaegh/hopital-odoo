from odoo import api, fields, models

class dossierpatient(models.Model):
    _name = 'dossierpatient'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='id_pat'

    num_dossier=fields.Char(string="N° Dossier",default="DS/")
    nombre_piece= fields.Integer()
    id_pat= fields.Many2one("patient",string='Patient')
    ids_doc=fields.Many2many("employe",string="Les docteurs")
    image=fields.Binary(string='Image') 
    id_conusltation_patient=fields.One2many("consultation","id_dossier",string="Les consultations")
    id_traitement_patient=fields.One2many("traitement","id_dossier",string="Les traitements")
    
    statut_dossier=fields.Selection([
        ('ouvert','ouvert'),
        ('fermé','fermé')
    ],default='ouvert',string="statut dossier",readonly=0,store=1)
    active=fields.Boolean(string="Etat Active",compute='check_statut',readonly=0)
    test=fields.Char()
    @api.onchange('active')
    def _onchange_active(self):
        for rec in self:
            if rec.active:
                rec.statut_dossier = 'ouvert'
            else:
                rec.statut_dossier = 'fermé'


    @api.depends("statut_dossier")
    def check_statut(self):
        for rec in self :
            if rec.statut_dossier=='ouvert':
                rec.active=True
            else:
                rec.active=False


    @api.constrains('statut_dossier')
    def _check_dossier_statut(self):
        for rec in self:
            if rec.statut_dossier == 'fermé':
                rec.active = False
    