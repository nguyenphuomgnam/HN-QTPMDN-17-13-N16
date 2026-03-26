import requests
import json

# Dán Key MỚI của bạn vào đây
API_KEY = "AIzaSyDQmYyDzOZa2hUhc3kjfPKXxx963Sze8A4" 

url = f"https://generativelanguage.googleapis.com/v1beta/models?key={API_KEY}"

try:
    response = requests.get(url)
    if response.status_code == 200:
        models = response.json().get('models', [])
        print("✅ KẾT NỐI THÀNH CÔNG! DANH SÁCH MODEL CỦA BẠN:")
        found_flash = False
        for m in models:
            # Chỉ in ra những model dùng để tạo nội dung (generateContent)
            if "generateContent" in m['supportedGenerationMethods']:
                print(f"- {m['name']}")
                if "gemini-1.5-flash" in m['name']:
                    found_flash = True
        
        if found_flash:
            print("\n=> KHUYÊN DÙNG: gemini-1.5-flash")
        else:
            print("\n=> Key này chưa kích hoạt Flash, hãy thử model khác trong list trên.")
            
    else:
        print(f"❌ Lỗi kết nối: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Lỗi code: {e}")