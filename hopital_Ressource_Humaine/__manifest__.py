# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name' : 'hopital_RH',
    'author' : 'hicham',
    'version' : '17.0.0.1.0',
    'summary': 'hopital management',
    'description': """ """,
    'category': '',
    'website': '',
    
    'depends': ['base','mail'],
    'data': [
            'security/ir.model.access.csv',
            'security/security.xml',
            'views/congehistorique.xml',
            'views/employe.xml',
            'views/departement.xml',
            'views/fonction.xml',
            'views/abscence.xml',
            'views/salaire.xml',
            'views/historiqueabs.xml',
            'views/conge.xml',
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
