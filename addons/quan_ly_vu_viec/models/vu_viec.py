from odoo import models, fields, api
import requests
import json

class VuViec(models.Model):
    _name = 'ql.vu.viec'
    _description = 'Hồ sơ Vụ việc pháp lý'
    _rec_name = 'ten_vu_viec'

    # --- 1. ĐỊNH DANH VỤ VIỆC ---
    ma_vu_viec = fields.Char(string='Mã hồ sơ', required=True, default='Mới', copy=False)
    ten_vu_viec = fields.Char(string='Tên vụ việc', required=True)
    
    loai_hinh = fields.Selection([
        ('tu_van', 'Tư vấn pháp lý'),
        ('to_tung', 'Tranh tụng / Kiện tụng')
    ], string='Loại hình', default='tu_van', required=True)

    # --- 2. CÁC BÊN THAM GIA ---
    khach_hang_id = fields.Many2one('ql.khach.hang', string='Thân chủ', required=True)
    luat_su_id = fields.Many2one('ql.nhan.su', string='Luật sư phụ trách', required=True)

    # --- 3. NỘI DUNG & AI ---
    noi_dung = fields.Text(string='Nội dung yêu cầu')
    ai_tom_tat = fields.Text(string='AI Tóm tắt hồ sơ', readonly=True)
    ai_goi_y = fields.Text(string='Gợi ý hướng giải quyết', readonly=True)
    
    # TRƯỜNG MỚI: EMAIL DỰ THẢO
    email_du_thao = fields.Html(string='Email dự thảo tư vấn')

    # --- 4. TIẾN ĐỘ & TRẠNG THÁI ---
    ngay_bat_dau = fields.Date(string='Ngày tiếp nhận', default=fields.Date.today)
    han_xu_ly = fields.Date(string='Hạn xử lý (Deadline)')
    
    trang_thai = fields.Selection([
        ('moi', 'Mới tiếp nhận'),
        ('dang_xu_ly', 'Đang xử lý'),
        ('cho_toa', 'Đã nộp đơn/Chờ Tòa'),
        ('ket_thuc', 'Hoàn thành')
    ], string='Trạng thái', default='moi')

    tong_phi = fields.Float(string='Tổng phí tạm tính')
    van_ban_ids = fields.One2many('ql.van.ban', 'vu_viec_id', string='Danh sách tài liệu')

    # --- HÀM TỰ ĐỘNG NHẢY PHÍ ---
    @api.onchange('loai_hinh')
    def _onchange_loai_hinh(self):
        # Hàm này sẽ tự động kích hoạt ngay khi bạn vừa click chọn Loại hình trên màn hình
        if self.loai_hinh == 'tu_van':
            self.tong_phi = 5000000    # Nhảy 5 triệu
        elif self.loai_hinh == 'to_tung':
            self.tong_phi = 20000000   # Nhảy 20 triệu
        else:
            self.tong_phi = 0

    # --- HÀM 1: TỰ ĐỘNG SINH MÃ HỒ SƠ ---
    @api.model
    def create(self, vals):
        if vals.get('ma_vu_viec', 'Mới') == 'Mới':
            vals['ma_vu_viec'] = self.env['ir.sequence'].next_by_code('ql.vu.viec') or 'HS-Draft'
        return super(VuViec, self).create(vals)

    # --- HÀM 2: GỌI GEMINI PHÂN TÍCH (ĐỌC ẢNH/PDF) ---
    def action_ai_analyze(self):
        for rec in self:
            if not rec.noi_dung:
                continue 
            
            api_key = "AIzaSyDQmYyDzOZa2hUhc3kjfPKXxx963Sze8A4" 
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={api_key}"
            headers = {"Content-Type": "application/json"}
            
            prompt = f"""
            Bạn là trợ lý luật sư. Hãy phân tích hồ sơ vụ việc dựa vào nội dung khách hàng trình bày và CÁC TÀI LIỆU ĐÍNH KÈM (nếu có).
            NỘI DUNG TRÌNH BÀY: "{rec.noi_dung}"
            ---
            YÊU CẦU TRẢ VỀ ĐÚNG ĐỊNH DẠNG SAU:
            PHẦN 1: TÓM TẮT
            - Nguyên đơn: ...
            - Bị đơn: ...
            - Mâu thuẫn chính: ...
            - Thông tin từ tài liệu đính kèm: ...
            
            PHẦN 2: GỢI Ý
            - Cơ sở pháp lý: ...
            - Đánh giá chứng cứ: ...
            - Các bước cần làm: ...
            """

            parts_data = [{"text": prompt}]
            
            for doc in rec.van_ban_ids:
                if doc.file_dinh_kem and doc.ten_van_ban:
                    ext = doc.ten_van_ban.lower().split('.')[-1]
                    mime_type = ""
                    if ext in ['jpg', 'jpeg']: mime_type = "image/jpeg"
                    elif ext == 'png': mime_type = "image/png"
                    elif ext == 'pdf': mime_type = "application/pdf"
                    
                    if mime_type:
                        base64_string = doc.file_dinh_kem.decode('utf-8')
                        parts_data.append({"inlineData": {"mimeType": mime_type, "data": base64_string}})

            payload = {"contents": [{"parts": parts_data}]}
            
            try:
                response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=20)
                if response.status_code == 200:
                    data = response.json()
                    if 'candidates' in data and data['candidates']:
                        text_result = data['candidates'][0]['content']['parts'][0]['text']
                        if "PHẦN 2: GỢI Ý" in text_result:
                            parts = text_result.split("PHẦN 2: GỢI Ý")
                            rec.ai_tom_tat = parts[0].replace("PHẦN 1: TÓM TẮT", "").strip()
                            rec.ai_goi_y = parts[1].strip()
                        else:
                            rec.ai_tom_tat = text_result
                            rec.ai_goi_y = "AI trả về kết quả nhưng không đúng định dạng mẫu."
                    else:
                        rec.ai_tom_tat = "Không nhận được phản hồi từ AI."
                        rec.ai_goi_y = str(data)
                else:
                    rec.ai_tom_tat = f"Lỗi Google: {response.status_code}"
                    rec.ai_goi_y = response.text
            except Exception as e:
                rec.ai_tom_tat = "Lỗi hệ thống Python"
                rec.ai_goi_y = str(e)

    # --- HÀM 3: AI TỰ ĐỘNG SOẠN EMAIL ---
    def action_draft_email(self):
        for rec in self:
            if not rec.ai_tom_tat:
                rec.email_du_thao = "<p style='color:red;'>Vui lòng chạy 'AI Phân tích' trước khi soạn Email!</p>"
                continue
                
            api_key = "AIzaSyDQmYyDzOZa2hUhc3kjfPKXxx963Sze8A4" 
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={api_key}"
            headers = {"Content-Type": "application/json"}
            
            # Câu lệnh yêu cầu AI đóng vai Luật sư viết thư
            prompt = f"""
            Bạn là một Luật sư chuyên nghiệp tại văn phòng "Smart Law Firm".
            Hãy soạn một email tư vấn pháp lý gửi cho thân chủ có tên là "{rec.khach_hang_id.ho_ten}".
            
            Dựa trên kết quả phân tích sau:
            - Tóm tắt vụ việc: {rec.ai_tom_tat}
            - Hướng giải quyết: {rec.ai_goi_y}
            
            Yêu cầu:
            - Trả về DƯỚI DẠNG MÃ HTML (chỉ dùng các thẻ <p>, <ul>, <li>, <strong>, <b>, <br>).
            - Không giải thích gì thêm, không bọc trong thẻ ```html.
            - Email phải lịch sự, đồng cảm với khách hàng, giải thích dễ hiểu.
            - Cuối thư có lời chào từ Luật sư phụ trách: {rec.luat_su_id.ho_ten}.
            """

            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            
            try:
                response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=15)
                if response.status_code == 200:
                    data = response.json()
                    if 'candidates' in data and data['candidates']:
                        html_content = data['candidates'][0]['content']['parts'][0]['text']
                        # Xóa bỏ các ký tự thừa nếu AI lỡ sinh ra
                        html_content = html_content.replace("```html", "").replace("```", "").strip()
                        rec.email_du_thao = html_content
                else:
                    rec.email_du_thao = f"<p>Lỗi gọi API: {response.status_code}</p>"
            except Exception as e:
                rec.email_du_thao = f"<p>Lỗi hệ thống: {str(e)}</p>"

    # --- HÀM 4: NÚT GỬI EMAIL TỰ ĐỘNG (HIỂN THỊ POPUP) ---
    def action_send_email(self):
        for rec in self:
            # 1. Kiểm tra xem khách hàng có email chưa
            if not rec.khach_hang_id.email:
                # Báo lỗi bằng Popup đỏ
                return {
                    'type': 'ir.actions.client',
                    'tag': 'display_notification',
                    'params': {
                        'title': 'Cảnh báo!',
                        'message': 'Thân chủ này chưa có địa chỉ Email. Vui lòng cập nhật bên hồ sơ Khách hàng!',
                        'type': 'danger',
                        'sticky': False,
                    }
                }
            
            # 2. Tạo nội dung gói Email để Odoo gửi đi (Lưu nháp vào hệ thống)
            mail_values = {
                'subject': f"[Smart Law Firm] Tư vấn pháp lý hồ sơ: {rec.ten_vu_viec}",
                'body_html': rec.email_du_thao,
                'email_to': rec.khach_hang_id.email,
            }
            mail = self.env['mail.mail'].sudo().create(mail_values)
            mail.send()
            
            # 3. Trả về thông báo Popup màu xanh lá cây góc phải màn hình
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Thành công',
                    'message': f'Đã gửi email tư vấn tới: {rec.khach_hang_id.email}',
                    'type': 'success',
                    'sticky': False,
                    'next': {'type': 'ir.actions.act_window_close'},
                }
            }

    # --- CÁC HÀM WORKFLOW ---
    def action_tiep_nhan(self):
        self.write({'trang_thai': 'dang_xu_ly'})
        
    def action_hoan_thanh(self):
        self.write({'trang_thai': 'ket_thuc'})