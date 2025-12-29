from odoo import api, fields, models
import base64
from odoo.exceptions import ValidationError
from datetime import datetime


class commande(models.Model):
    _name = 'commande'
    _inherit=['mail.thread','mail.activity.mixin']
    _rec_name='reference'
    
    priority=fields.Selection([
      ('0','urgent'),
      ('1','urgent'),
    ],string="Priority")
    reference=fields.Char(default="BDC/-",string="Reference",readonly=1)
    date_commande=fields.Datetime(string='Date commande')
    des=fields.Char(string="Description")
    adresse=fields.Char(string="Adresse")
    status=fields.Selection([
      ('draft', 'Brouillon'),
      ('pret', 'Pret'),
      ('sent','Envoyé'),
      ('cancelled', 'Annulé'),
      ('done', 'Terminé'),

    ],string="Statut commande",default="draft")
    type_produit=fields.Selection([
      ('medicament','medicament'),
      ('equiment_materiel','equipement et materiel'),

    ],string="Type Produit")

    montant=fields.Float(string='Montant en (dh)',compute='compute_montant')
    date_livraison=fields.Datetime(string='Date livraison',readonly=1)
    methode_paie=fields.Selection([
      ('cash', 'Espèces'),
      ('credit_card', 'Carte de crédit'),
      ('bank_transfer', 'Virement bancaire'),
      ('check', 'Chèque'),
    ],string='Methode payement')
    id_fournisseur=fields.Many2one("fournisseur",string="Fournisseur")
    ids_commande=fields.One2many("ligne_commande","id_commande",string="Les commandes")
    note=fields.Text(string=" ")
    num_compte=fields.Char(string="N° Compte")
    num_carte=fields.Char(string="N° Credit card")
    num_cheque=fields.Char(string="N° Chéque")
    id_dept=fields.Many2one('departement',string='Departement')
    
    @api.model
    def create(self, vals):
      res = super(commande, self).create(vals)
      if res.reference == "BDC/-":
        res.reference = self.env['ir.sequence'].next_by_code('commande_seq')
      return res



    def action_encours(self):
        for rec in self:
            rec.status = 'pret'  
            rec.create_movement()

    @api.model
    def send_email(self, recipient_email):
        
        idMailServer = self.env['ir.mail_server'].sudo().search([('name', '=', 'hopital_odoo')],limit=1)
        if idMailServer:
            mail_server = idMailServer[0]
            mailfrom    = mail_server.smtp_user
            report = self.env['ir.actions.report']._render_qweb_pdf("hopital_stock.fournisseur_report", self.id)
            filename = str(self.reference) + '.pdf'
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
            msg = idMailServer.build_email(mailfrom,recipient_email,"Commande","Veuillez traiter la commande et Restez en contact avec moi",attachments=email_attachments)
            idMailServer.send_email(msg)
    
    def action_sent(self):
        for rec in self:
            rec.status = 'sent'
            self.send_email(self.id_fournisseur.mail) 
            rec.create_movement()
            

     
            

    def action_annule(self):
        """Annuler la commande."""
        for rec in self:
            rec.status = 'cancelled' 
            rec.create_movement()
 


    @api.depends('status')
    def create_reception_on_done(self):
        for record in self:
            if record.status=='done':
                self.env['receptioncommande'].sudo().create({
                    'id_commande':record.id,
                    'date_commande':record.date_commande,
                    'date_recep':record.date_livraison,
                    'type_produit':record.type_produit,
                    'statut':record.status,
                   
                })

    @api.depends("ids_commande","status")
    def update_stock_dispo(self):
     for record in self:
        if record.type_produit == "medicament" and record.status == 'done':
            for line in record.ids_commande:
                medicament_exists = False
                for emplacement in line.id_emp.stock.id_line:
                    if line.id_medicament.id==emplacement.id_medicament.id:
                        emplacement.quantite+=line.quantite
                        medicament_exists = True
                        break
                if not medicament_exists:
                   
                    new_line = self.env['line'].create({
                        'id_medicament': line.id_medicament.id,
                        'quantite': line.quantite,
                    })
                    line.id_emp.stock.id_line += new_line
                    
        if record.type_produit == "equiment_materiel" and record.status == 'done':
            for line in record.ids_commande:
                medicament_exists = False
                for emplacement in line.id_emp.stock.id_line:
                    if line.id_equipement.id==emplacement.id_equi.id:
                        emplacement.quantite+=line.quantite
                        medicament_exists = True
                        break
                if not medicament_exists:
                   
                    new_line = self.env['line'].create({
                        'id_equi': line.id_equipement.id,
                        'quantite': line.quantite,
                    })
                    line.id_emp.stock.id_line += new_line

                    
    def create_sortie(self):
        for rec in self:
            if rec.status == 'done':
                
                self.env['sortie'].sudo().create({
                            'departement_id': rec.id_dept.id,
                            'date': rec.date_commande,
                            'montant': rec.montant,
                            'motif': 'commande',
                        })  
                
    def action_termine(self):
        for rec in self:
            rec.status='done'
            rec.date_livraison = fields.Datetime.now()
            rec.create_movement()
            rec.create_reception_on_done()
            rec.update_stock_dispo()
            rec.create_sortie() 

   
    
    @api.depends('status')
    def create_movement(self):
     for record in self:
        if record.status in ('done', 'pret', 'cancelled'):
            vals = {
                'id_mov': record.reference,
                'type_movement': "Reception",
                'type_produit': record.type_produit,
                'date_commande': record.date_commande,
                'date_movement': fields.Datetime.now(),  
                'status': record.status, 
            }
            self.env['mouvement'].sudo().create(vals)

    @api.depends('ids_commande.quantite', 'ids_commande.id_medicament.prix', 'ids_commande.id_equipement.prix')
    def compute_montant(self):
      for record in self:
         total = 0.0
         for line in record.ids_commande:
                    if line.id_medicament:  
                        total+=line.quantite*line.id_medicament.prix
                        
                    elif line.id_equipement: 
                        total+=line.quantite*line.id_equipement.prix
                        
         record.montant = total

    def ajuster_date_liv(self):
        """Ajuster la date de livraison à la date et l'heure actuelles."""
        for rec in self:
            rec.date_livraison = fields.Datetime.now()


          