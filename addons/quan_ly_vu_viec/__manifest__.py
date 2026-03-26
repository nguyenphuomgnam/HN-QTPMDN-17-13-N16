{
    'name': 'Quản lý Nhân sự Luật',
    'version': '1.0',
    'summary': 'Hồ sơ Luật sư',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'views/vu_viec_view.xml',
        'reports/vu_viec_report.xml',
    ],
    'application': True,
}