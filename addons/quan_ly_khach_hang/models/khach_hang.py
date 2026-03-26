from odoo import models, fields

class KhachHang(models.Model):
    _name = 'ql.khach.hang'
    _description = 'Hồ sơ Thân chủ / Khách hàng'
    _rec_name = 'ho_ten' # Để khi tìm kiếm sẽ hiện tên thay vì ID

    # --- PHẦN 1: THÔNG TIN CƠ BẢN ---
    ma_khach_hang = fields.Char(string='Mã khách hàng', required=True, copy=False, default='Mới')
    ho_ten = fields.Char(string='Họ tên / Tên Doanh nghiệp', required=True)
    anh_dai_dien = fields.Image(string='Ảnh đại diện')
    
    loai_khach = fields.Selection([
        ('ca_nhan', 'Cá nhân'),
        ('doanh_nghiep', 'Doanh nghiệp')
    ], string='Loại khách hàng', default='ca_nhan', required=True)

    # --- PHẦN 2: ĐỊNH DANH PHÁP LÝ (Quan trọng cho Tòa án) ---
    # Dành cho Cá nhân
    cmnd_cccd = fields.Char(string='Số CMND/CCCD')
    ngay_cap = fields.Date(string='Ngày cấp')
    noi_cap = fields.Char(string='Nơi cấp')
    ngay_sinh = fields.Date(string='Ngày sinh')
    gioi_tinh = fields.Selection([('nam', 'Nam'), ('nu', 'Nữ')], string='Giới tính')
    
    # Dành cho Doanh nghiệp
    ma_so_thue = fields.Char(string='Mã số thuế')
    nguoi_dai_dien = fields.Char(string='Người đại diện pháp luật')
    chuc_vu_dai_dien = fields.Char(string='Chức vụ người đại diện')

    # --- PHẦN 3: LIÊN HỆ ---
    so_dien_thoai = fields.Char(string='Số điện thoại', required=True)
    email = fields.Char(string='Email')
    dia_chi = fields.Text(string='Địa chỉ liên hệ')

    # --- PHẦN 4: GHI CHÚ ---
    ghi_chu = fields.Text(string='Ghi chú thêm')