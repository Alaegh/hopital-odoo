# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name' : 'hopital_patient',
    'author' : 'hicham',
    'version' : '17.0.0.1.0',
    'summary': 'hopital management',
    'description': """ """,
    'category': '',
    'website': '',
    'depends': ['base','mail','hopital_stock','hopital_Ressource_Humaine','taxes'],
    'data': [   
                
                'security/ir.model.access.csv',
                'security/security.xml',
                'views/patient.xml',
                'views/consultation.xml',
                'views/traitement.xml',
                'views/historique_consultation.xml',
                'views/historique_traitement.xml',
                'views/dossierpatient.xml',
                'views/appointement.xml',
                
                'views/acheter.xml',
                'report/report_ordonnance.xml',
                'views/basemenu.xml',
    
            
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
