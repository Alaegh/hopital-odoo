# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name' : 'hopital_stock',
    'author' : 'hicham',
    'version' : '17.0.0.1.0',
    'summary': 'hopital management',
    'description': """ """,
    'category': '',
    'website': '',
    'depends': ['base','mail','hopital_Ressource_Humaine'],
    'data': [   
                'security/security.xml',
                'security/ir.model.access.csv',
               
                'data/sequence.xml',
                'views/fournisseur.xml',
                'views/equipementview.xml',
                'views/medicamentview.xml',
                'views/maintenance.xml',
                'views/emplacement.xml',
                'views/commande.xml',
                'views/reception.xml',
                'views/interne.xml',
                'views/mouvement.xml',
                'views/sortiemedi.xml',
                'views/stock_quan_emplacement.xml',
                'views/basemenu.xml',
                'reports/report_commande.xml',
                'reports/report_interne.xml',
                'reports/report_fournisseur.xml',
                'wizard/ajuster_quantite_wizard.xml',
   
            
    ],
   

    'installable': True,
    'application': True,
    'assets': {
        'web._assets_primary_variables': [
        ],
        'web.assets_backend': [
         
        ],
        'web.assets_frontend': [
            
        ],
        'web.assets_tests': [
          
        ],
        'web.qunit_suite_tests': [
            
        ],
        'web.report_assets_common': [
           
        ],
        'web.report_assets_pdf': [
           
        ],
    },
    'license': 'LGPL-3',
}
