from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import logging
from datetime import timedelta



class Traitement(models.Model):
    _name = 'traitement'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'fullname'

    priority = fields.Selection([ 
        ('0', 'urgent'),
        ('1', 'urgent'),
    ], string="Priority")
    reference = fields.Char(default="TRAIT/-", string="Reference", readonly=True)
    fullname = fields.Char(compute='get_fullname')
    date_traitement = fields.Datetime(string="date début")
    date_fin = fields.Datetime(string="date fin")
    type_de_traitement = fields.Selection([
        ('chirurgie', 'Chirurgie'),
        ('medicament', 'Médicament'),
        ('radiotherapie', 'Radiothérapie'),
        ('chimiotherapie', 'Chimiothérapie'),
        ('physiotherapie', 'Physiothérapie'),
        ('psychoterapie', 'Psychothérapie'),
        ('autre', 'Autre'),
    ], string='Type de traitement')
    nom = fields.Char(string="Nom de traitement")
    duree_traitement = fields.Integer(string="Durée du traitement (en minutes)")
    description_traitement = fields.Char()
    id_pat = fields.Many2one("patient", string="Patient")
    taritement_medicament_line_ids = fields.One2many("taritement_medicament_line", "traitement_id", string="Médicaments")
    id_docteur = fields.Many2one("employe", string="Docteur")
    prix_traitement = fields.Float(string="Prix Traitement")
    statut = fields.Selection([
        ("brouillon", "Brouillon"),
        ("en_cour", "En cours"),
        ("done", "Terminé"),
        ("cancelled", "Annulé")
    ], default="brouillon")
    id_dossier = fields.Many2one("dossierpatient")
    id_consultation = fields.Many2one("consultation")
    start_in_progress = fields.Datetime(string="Début de l'état en cours")
    end_date = fields.Datetime(string="Date de fin", compute="_compute_end_date", store=True)
    Nom = fields.Char(string="Nom de traitement")
    status_paiement = fields.Boolean(default=False)

    date_fin=fields.Datetime(string="Date Fin")
    prochaine_planif = fields.Datetime(
        string='prochaine Traitement'   
    )
    salle=fields.Char(string="salle de Traitement")
    

    @api.depends('id_pat.prenom_pat', 'id_pat.nom_pat')
    def get_fullname(self):
        for record in self:
            if record.id_pat.prenom_pat and record.id_pat.nom_pat:
                record.fullname = f"{record.id_pat.prenom_pat} {record.id_pat.nom_pat}"
            else:
                record.fullname = ''

    @api.model
    def create(self, vals):
        res = super(Traitement, self).create(vals)
        if res.reference == "TRAIT/-":
            res.reference = self.env['ir.sequence'].next_by_code('traitement_seq')
        res.create_historique()
        res.id_consultation.has_traitement=True
        return res

    def action_confirmer(self):
        for rec in self:
            rec.statut = 'en_cour'
            rec.start_in_progress = fields.Datetime.now()
            rec.create_historique()

    def action_termine(self):
        for rec in self:
            rec.statut = 'done'
            if rec.id_pat and rec.id_dossier:
                rec.id_dossier.write({'traitements_ids': [(4, rec.id)]})
            rec.create_historique()
           
            rec.check_double()

    def action_annule(self):
        for rec in self:
            rec.statut = 'cancelled'
            rec.create_historique()

    @api.depends('statut')
    def create_historique(self):
        for record in self:
            if record.statut in ('done', 'en_cour', 'cancelled','brouillon'):
                vals = {
                    'ref': record.reference,
                    'id_pat': record.id_pat.id,
                    'docteur': record.id_docteur.id,
                    'date': record.date_traitement,
                    'date_movement': fields.Datetime.now(),
                    'statut': record.statut,
                }
                self.env['historique_traitement'].sudo().create(vals)

    @api.depends('statut')
    def create_sortie(self):
        for record in self:
            if record.statut == 'done':
                for line in record.taritement_medicament_line_ids:
                    vals = {
                        'ref': record.reference,
                        'patient': record.id_pat.fullname,
                        'medicament': line.medicament_id.nom,
                        'quantite': line.quantity,
                        'date': record.date_traitement,
                        'date_mouvement': fields.Datetime.now(),
                    }
                    self.env['sortiemedi'].sudo().create(vals)

    @api.depends('taritement_medicament_line_ids.medicament_id', 'taritement_medicament_line_ids.quantity')
    def check_double(self):
        for rec in self:
            medicament_set = set()
            for record in rec.taritement_medicament_line_ids:
                if record.medicament_id in medicament_set:
                    raise ValidationError("Le même médicament ne peut pas être ajouté deux fois dans le traitement.")
                else:
                    medicament_set.add(record.medicament_id)

    @api.depends('taritement_medicament_line_ids.medicament_id', 'taritement_medicament_line_ids.quantity')
    def onchange_quantity(self):
        for rec in self:
            for line in rec.taritement_medicament_line_ids:
                for record in line.emplacement_id.stock.id_line:
                    if record.id_medicament.id == line.medicament_id.id:
                        if record.quantite < line.quantity:
                            raise ValidationError(f"IMPOSSIBLE!!! Veuillez recharger le stock {line.medicament_id.nom}")
                        else:
                            record.quantite -= line.quantity

    @api.onchange("id_pat")
    def get_dossier_auto(self):
        for rec in self:
            if rec.id_pat:
                dossier_patient = self.env['dossierpatient'].search([('id_pat', '=', rec.id_pat.id)], limit=1)
                if dossier_patient:
                    rec.id_dossier = dossier_patient.id
                else:
                    rec.id_dossier = ""

    def action_reservation(self):
        for rec in self:
            if rec.date_traitement and rec.date_fin:
                
                
                return {
                    'type': 'ir.actions.act_window',
                    'name': "Reservation",
                    'res_model': 'reservation_salle',
                    'view_mode': 'form',
                    'target': 'current',
                    'context': {
                        'default_type_reservation' : 'traitement',
                        'default_id_traitement': rec.id,
                        
                        'default_date_debut': rec.date_traitement,
                        'default_date_fin': rec.date_fin
                    }
                }                

    # @api.depends('date_traitement', 'duree_traitement')
    # def _compute_end_date(self):
    #     for rec in self:
    #         if rec.date_traitement and rec.duree_traitement:
    #             rec.end_date = rec.date_traitement + timedelta(minutes=rec.duree_traitement)
    #         else:
    #             rec.end_date = False

    # def write(self, vals):
    #     if 'statut' in vals:
    #         if vals['statut'] == 'en_cour':
    #             vals['start_in_progress'] = fields.Datetime.now()
    #         super(Traitement, self).write(vals)
    #         self.create_historique()
    #     else:
    #         super(Traitement, self).write(vals)
    #     return True

    # @api.model
    # def _cron_update_traitement(self):
    #     now = fields.Datetime.now()
    #     traitements = self.search([
    #         ('statut', '=', 'en_cour'),
    #         ('end_date', '<=', now)
    #     ])
    #     for traitement in traitements:
    #         traitement.statut = 'done'
    #         traitement.onchange_quantity()
    #         traitement.create_sortie()
    #ajouter alae
    @api.depends('date_traitement', 'duree_traitement')
    def _compute_end_date(self):
        for rec in self:
            if rec.date_traitement and rec.duree_traitement:
                rec.end_date = rec.date_traitement + timedelta(minutes=rec.duree_traitement)
            else:
                rec.end_date = False

    def write(self, vals):
        if 'statut' in vals:
            if vals['statut'] == 'en_cour':
                vals['start_in_progress'] = fields.Datetime.now()
            super(Traitement, self).write(vals)
            self.create_historique()
        else:
            super(Traitement, self).write(vals)
        return True
    
    @api.model
    def _cron_update_traitement(self):
        now = fields.Datetime.now()
        traitements_brouillon = self.search([
            ('statut', '=', 'brouillon'),
            ('date_traitement', '<=', now)
        ])
        for traitement in traitements_brouillon:
            traitement.statut = 'en_cour'
            traitement.start_in_progress = now
            traitement.create_historique()

        traitements_en_cour = self.search([
            ('statut', '=', 'en_cour'),
            ('date_fin', '<=', now)
        ])
        for traitement in traitements_en_cour:
            traitement.statut = 'done'
            traitement.onchange_quantity()
            traitement.create_sortie()
            traitement.create_historique() 

        traitements_planif = self.search([
            ('prochaine_planif', '!=', False)
        ])
        for traitement in traitements_planif:
            end_time = traitement.prochaine_planif + timedelta(minutes=traitement.duree_traitement)
            if now >= end_time:
                traitement.salle = ''
                traitement.prochaine_planif = False
                traitement.duree_traitement=0