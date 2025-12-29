{
    'name' : 'salle_operation',
    'author' : 'alae',
    'version' : '17.0.0.1.0',
    'summary': 'hopital management',
    'description': """ """,
    'category': '',
    'website': '',
    'depends': ['mail','hopital_patient','hopital_Ressource_Humaine','taxes','hopital_stock'],
    'data': [
            'security/security.xml',
            'security/ir.model.access.csv',
            'views/chambreview.xml',
            'views/reservation_salle.xml',
            'views/reservation_chambre_views.xml',
            'views/salle.xml',
            'views/operation.xml',
            'views/base_menu.xml'
            

           

    ],
     'installable': True,

    'application' : True,
}
