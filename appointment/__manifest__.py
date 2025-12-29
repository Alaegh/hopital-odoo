{
    'name' : 'appointment',
    'author' : 'alae',
    'version' : '17.0.0.1.0',
    'summary': 'hopital management',
    'description': """ """,
    'category': '',
    'website': '',
    'depends': ['mail','hopital_patient'],
    'data': [
            'security/ir.model.access.csv',

            'views/appointment.xml',
            
            
           
           
            'views/base_menu.xml'
            

           

    ],
     'installable': True,

    'application' : True,
}
