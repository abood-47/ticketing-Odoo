

{
    'name': 'Ticketing System',
    'version': '1.0.0',
    'category': 'Ticketing System',
    'author': 'Abdullah Ameereh',
    'sequence': -100,
    'summary': 'Ticketing Support System',
    'description': """  Ticketing Support System  """,
    'depends': ['mail','sale'],
    'data': [
        "security/security_access_data.xml",
        "security/ir.model.access.csv",
        "data/data.xml",
        "wizard/create_client_wizard.xml",
        "wizard/assign_employee.xml",
        "wizard/employee_reject.xml",
        "wizard/client_edit.xml",
        "views/menu.xml",
        "views/ticket_view.xml",
        "views/product.xml",
        "reports/report.xml",
        "reports/ticket_card.xml"
    ],
    'demo': [],
    'application': True,
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}


