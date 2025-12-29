{
    'name' : 'finance_facturation',
    'author' : 'alae',
    'version' : '17.0.0.1.0',
    'summary': 'hopital management',
    'description': """ """,
    'category': '',
    'website': '',
    'depends': ['mail','hopital_patient','salle_operation','hopital_Ressource_Humaine','hopital_laboratoire'],
    'data': [
            'security/ir.model.access.csv',

            'views/factures.xml',
            
            'views/paiement.xml',
            'views/budget.xml',
            'views/tarification.xml',
            'views/sortie.xml',
            'views/entree.xml',
            'reports/facture_report.xml',
           
           
            'views/base_menu.xml'
            

           

    ],
     'installable': True,

    'application' : True,
}
