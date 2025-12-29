from odoo import api, fields, models
import base64

class test_analyse(models.Model):
    _name = 'test_analyse'
    # _rec_name = 'fullname'
    _inherit = ['mail.thread','mail.activity.mixin']
    _description='Analyse'

    # fullname = fields.Char(compute='get_fullname')
    id_pat=fields.Many2one("patient",string="Patient")
    prelevement = fields.Char()
    valeur_trouver = fields.Float()
    valeur_ref = fields.Char()
    unite = fields.Char()
    resultat = fields.Char() 
    date_test = fields.Datetime()
    description = fields.Char() 
    medecin_demande_test = fields.Char() 
    prix_analyse = fields.Float()
    demande_id=fields.Many2one('demande_analyse',string='Demande ')
    laboratoire_id=fields.Many2one('laboratoire',string='Laboratoire')
    id_dossier=fields.Many2one("dossierpatient")
    dossier=fields.Many2one("dossierpatient",string="dossier")
    nom_laboratoire=fields.Char(related='laboratoire_id.nom_laboratoire')
    type_SELECTION = [
        ('nfs', 'NFS - Numération Formule Sanguine'),
        ('biochimie', 'Biochimie'),
        ('hematologie', 'Hématologie'),
        ('immunologie', 'Immunologie'),
        ('microbiologie', 'Microbiologie'),
        ('parasitologie', 'Parasitologie'),
        ('cytologie', 'Cytologie'),
        ('histologie', 'Histologie'),
        ('virologie', 'Virologie'),
        ('endocrinologie', 'Endocrinologie'),
        ('genetique', 'Génétique'),
        ('toxicologie', 'Toxicologie'),
        ('serologie', 'Sérologie'),
        ('autre', 'Autre')
    ]
    etat_demande = fields.Selection([
        
        ('0', 'Normal'),
        ('1', 'Urgent')
    ], string='État de la Demande', default='0')
    type_analyse = fields.Selection(type_SELECTION, string='Type d\'Analyse')
    
    status_analyse = fields.Char()
    
    etat_SELECTION = [
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
        ('annule', 'Annulé')
    ]
    
    etat_analyse = fields.Selection(etat_SELECTION, string='État de l\'Analyse',default='en_cours')
    status_analyse=fields.Char()
    refa=fields.Char(string="Reference",default='AT/-',readonly=True)
    dossier_id=fields.Many2one("dossierpatient",string="dossier")
    dossier=fields.Many2one("dossierpatient",string="dossier")
    laboratoire = fields.Many2one("laboratoire")
    status_paiement = fields.Boolean(default=False)
    

    @api.onchange("id_pat")
    def get_dossier_auto(self):
        for rec in self:
            if rec.id_pat:
                dossier_patient = self.env['dossierpatient'].search([('id_pat', '=', rec.id_pat.id)], limit=1)
                if dossier_patient:
                    rec.dossier_id = dossier_patient.id
                else:
                    rec.dossier_id=""
    # id_fact = fields.Many2one("factures")
  
    # @api.depends('id_pat.prenom_pat','id_pat.prenom_pat')
    # def  get_fullname(self):
    #     for record in self:
    #         if(record.id_pat.prenom_pat==False or record.id_pat.prenom_pat==False) :
    #          record.fullname=''
           
    #         else :
    #          record.fullname = str(record.id_pat.prenom_pat) + ' ' + str(record.id_pat.nom_pat)

    @api.onchange('type_analyse')
    def onchange_state_analyse(self):
        selected_state = self.type_analyse
        if selected_state == 'nfs':
            self.prix_analyse = 50
        elif selected_state == 'biochimie':
            self.prix_analyse = 60
        elif selected_state == 'hematologie':
            self.prix_analyse = 70
        elif selected_state == 'immunologie':
            self.prix_analyse = 80
        elif selected_state == 'microbiologie':
            self.prix_analyse = 90
        elif selected_state == 'parasitologie':
            self.prix_analyse = 100
        elif selected_state == 'cytologie':
            self.prix_analyse = 110
        elif selected_state == 'histologie':
            self.prix_analyse = 120
        elif selected_state == 'virologie':
            self.prix_analyse = 130
        elif selected_state == 'endocrinologie':
            self.prix_analyse = 140
        elif selected_state == 'genetique':
            self.prix_analyse = 150
        elif selected_state == 'toxicologie':
            self.prix_analyse = 160
        elif selected_state == 'serologie':
            self.prix_analyse = 170
        elif selected_state == 'autre':
            self.prix_analyse = 0 
            self._fields['prix_analyse'].readonly = False
        else:
            self.prix_analyse = 0
            self._fields['prix_analyse'].readonly = True

   

    # @api.onchange("id_patient")
    # def get_dossier_auto(self):
    #     for rec in self:
    #         if rec.id_patient:
    #             dossier_patient = self.env['dossierpatient'].search([('id_pat', '=', rec.id_patient.id)], limit=1)
    #             if dossier_patient:
    #                 rec.dossier_id = dossier_patient.id
    #             else:
    #                 rec.dossier_id = ""
   

    def action_termine(self):
        for rec in self:
            rec.write({
                'etat_analyse':'termine'
            })
            if rec.id_pat and rec.dossier_id.statut_dossier=='ouvert':
                rec.dossier_id.write({'id_test_analyse': [(4, rec.id)]}) 
        if self.etat_analyse == 'termine' and self.refa == "AT/-":
            self.refa= self.env['ir.sequence'].next_by_code('test_analyse') or 'AT/-'
            self.send_email(rec.id_pat.email)
        
    @api.model
    def send_email(self, recipient_email):
        
        idMailServer = self.env['ir.mail_server'].sudo().search([('name', '=', 'hopital_odoo')],limit=1)
        if idMailServer:
            mail_server = idMailServer[0]
            mailfrom    = mail_server.smtp_user
            report = self.env['ir.actions.report']._render_qweb_pdf("hopital_laboratoire.analyse_report", self.id)
            filename = str(self.refa) + '.pdf'
            attachments = self.env['ir.attachment'].create({
                'name': filename,
                'type': 'binary',
                'datas': base64.b64encode(report[0]),
                'res_model': 'commande',
                'res_id': self.ids[0],
                'mimetype': 'application/x-pdf'
            })
            
            email_attachments = [
                (a['name'], base64.b64decode(a['datas']), a['mimetype'])
                for a in attachments.sudo().read(['name', 'datas', 'mimetype']) if a['datas'] is not False
            ]
            # report_template_id = self.env.ref('hopital_stock.fournisseur_report')._render_qweb_pdf(self.id)
            msg = idMailServer.build_email(mailfrom,recipient_email,"Recevoir analyse","voici votre resultat d analyse,veuillez telecharger le pdf",attachments=email_attachments)
            idMailServer.send_email(msg)

    def action_annule(self):
        for rec in self:
            rec.write({
                'etat_analyse':'annule'
            })
    @api.model
    def create(self, vals):
        record = super(test_analyse, self).create(vals)
        self.env['planning'].sudo().create({
            'analyse_id': record.id,
            'type_planning': 'analyse',
            'date_realisation': record.date_test,
        })
        return record
    
    @api.onchange("id_pat")
    def get_doosier_auto(self):
     for rec in self:
        if rec.id_pat:
            dossier_patient = self.env['dossierpatient'].search([('id_pat', '=', rec.id_pat.id)], limit=1)
            if dossier_patient:
                rec.id_dossier = dossier_patient.id
            else:
                rec.id_dossier=""
        
    # @api.model_create_multi
    # def create(self, vals):
    #     for vals in vals:
    #         vals['refa'] = self.env['ir.sequence'].next_by_code('test_analyse') or '/'
    #     return super(test_analyse, self).create(vals)
class dossierpatient(models.Model):
    _inherit='dossierpatient'
    id_test_analyse=fields.One2many("test_analyse","dossier")

