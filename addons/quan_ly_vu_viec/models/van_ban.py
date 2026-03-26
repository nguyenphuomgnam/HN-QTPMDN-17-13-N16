from odoo import models, fields

class VanBan(models.Model):
    _name = 'ql.van.ban'
    _description = 'Văn bản & Chứng cứ'

    ten_van_ban = fields.Char(string='Tên văn bản', required=True)
    file_dinh_kem = fields.Binary(string='File đính kèm', attachment=True)
    
    loai_van_ban = fields.Selection([
        ('chung_cu', 'Chứng cứ (Khách đưa)'),
        ('van_ban_luat', 'Văn bản tố tụng (Luật sư soạn)'),
        ('ban_an', 'Bản án/Quyết định (Tòa án)')
    ], string='Phân loại')
    
    # Liên kết ngược về Vụ việc
    vu_viec_id = fields.Many2one('ql.vu.viec', string='Thuộc vụ việc')
    
    ngay_nhap = fields.Date(string='Ngày nhập', default=fields.Date.today)
    
    do_mat = fields.Selection([
        ('thuong', 'Thường'),
        ('mat', 'Mật - Chỉ luật sư xem'),
        ('toi_mat', 'Tối mật - Chỉ Giám đốc xem')
    ], string='Độ mật', default='thuong')