{
    'name' : 'hopital_laboratoire',
    'author' : 'alae',
    'version' : '17.0.0.1.0',
    'summary': 'hopital management',
    'description': """ """,
    'category': '',
    'website': '',
    'depends': ['mail','hopital_patient','hopital_Ressource_Humaine'],
    'data': [
            'security/security.xml',
            'security/ir.model.access.csv',


            'views/planning.xml',
            'views/echantillon.xml',
            'views/demande_analyse.xml',
            'views/test_analyse.xml',
            'views/laboratoire.xml',
            'reports/reports_analyse.xml',
            'views/base_menu.xml'
            

           

    ],
     'installable': True,

    'application' : True,
}
