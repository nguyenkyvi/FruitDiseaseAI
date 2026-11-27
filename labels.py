CROPS = {
'Banana': ('Chuối', {'Cordana':'Đốm lá Cordana','Sigatoka':'Đốm lá Sigatoka','healthy':'Khỏe mạnh'}),
'Mango': ('Xoài', {'Anthracnose':'Thán thư','Bacterial_canker':'Loét vi khuẩn','Cutting_weevil':'Bọ cắt lá','Die_back':'Khô cành','Gall_midge':'Muỗi gây u lá','Powdery_mildew':'Phấn trắng','Sooty_mould':'Nấm bồ hóng','healthy':'Khỏe mạnh'}),
'Papaya': ('Đu đủ', {'Anthracnose':'Thán thư','Bacterial_spot':'Đốm vi khuẩn','Curl':'Xoăn lá','Mealybug':'Rệp sáp','Mite_damage':'Nhện hại','Mosaic':'Khảm lá','Ringspot':'Đốm vòng','healthy':'Khỏe mạnh'}),
'Guava': ('Ổi', {'Anthracnose':'Thán thư','Canker':'Loét','Dot':'Đốm lá','Rust':'Gỉ sắt','healthy':'Khỏe mạnh'}),
'Durian': ('Sầu riêng', {'Algal':'Đốm rong','Blight':'Cháy lá','Colletotrichum':'Bệnh Colletotrichum','Phomopsis':'Bệnh Phomopsis','Rhizoctonia':'Bệnh Rhizoctonia','healthy':'Khỏe mạnh'})}
CLASSES=sorted(f'{c}___{d}' for c,(_,ds) in CROPS.items() for d in ds)
def names(label):
    c,d=label.split('___'); return CROPS[c][0],CROPS[c][1][d]
def advice(label):
    _,d=label.split('___')
    if d=='healthy': return 'Tiếp tục theo dõi lá, tưới và bón phân phù hợp.'
    if d in {'Curl','Mosaic','Ringspot'}: return 'Cách ly cây nghi nhiễm, vệ sinh dụng cụ, kiểm tra côn trùng môi giới và nhờ chuyên gia xác nhận tác nhân.'
    if d in {'Mealybug','Mite_damage','Cutting_weevil','Gall_midge'}: return 'Kiểm tra mặt dưới lá và mật độ sinh vật gây hại; ưu tiên quản lý dịch hại tổng hợp.'
    return 'Kiểm tra triệu chứng trên nhiều lá, hạn chế làm ướt tán lá, vệ sinh dụng cụ và tham khảo cán bộ bảo vệ thực vật trước khi xử lý.'
