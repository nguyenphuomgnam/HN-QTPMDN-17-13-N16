from odoo import models, fields

class NhanSu(models.Model):
    _name = 'ql.nhan.su'
    _description = 'Hồ sơ Nhân sự / Luật sư'
    _rec_name = 'ho_ten' # Hiển thị tên khi chọn luật sư

    # --- THÔNG TIN CÁ NHÂN ---
    ma_nhan_vien = fields.Char(string='Mã Nhân viên', required=True, default='Mới')
    ho_ten = fields.Char(string='Họ và tên', required=True)
    anh_dai_dien = fields.Image(string='Ảnh đại diện')
    
    # --- CHUYÊN MÔN & CÔNG VIỆC ---
    chuc_vu = fields.Selection([
        ('luat_su', 'Luật sư'),
        ('chuyen_vien', 'Chuyên viên pháp lý'),
        ('thu_ky', 'Thư ký'),
        ('thuc_tap', 'Thực tập sinh')
    ], string='Chức vụ', default='luat_su')

    # Chuyên môn dùng để lọc việc (VD: Vụ ly hôn thì tìm ông Hôn nhân)
    chuyen_mon = fields.Selection([
        ('hinh_su', 'Hình sự'),
        ('dan_su', 'Dân sự'),
        ('dat_dai', 'Đất đai'),
        ('hon_nhan', 'Hôn nhân gia đình'),
        ('doanh_nghiep', 'Doanh nghiệp')
    ], string='Chuyên môn chính')

    # Quan trọng: Dùng để tính tiền (Billing)
    don_gia_gio = fields.Float(string='Phí dịch vụ (VNĐ/giờ)', default=1000000)
    
    # --- LIÊN HỆ ---
    email = fields.Char(string='Email nội bộ')
    so_dien_thoai = fields.Char(string='Số điện thoại')
    
    trang_thai = fields.Selection([
        ('dang_lam', 'Đang làm việc'),
        ('nghi_viec', 'Đã nghỉ việc')
    ], string='Trạng thái', default='dang_lam')