# Nội dung tham khảo, không phải chẩn đoán xác định.
DATA = {
'Banana___Cordana': ('Đốm nâu hình bầu dục, có thể có viền vàng.', 'Nghi nấm gây đốm lá Cordana.', 'Loại bỏ lá hư nặng khi phù hợp; giữ tán thông thoáng.', 'Vệ sinh vườn, tránh tưới làm ướt lá kéo dài.'),
'Banana___Sigatoka': ('Vệt nhỏ trên lá phát triển thành đốm sẫm, vùng lá có thể hoại tử.', 'Nghi nhóm nấm gây Sigatoka; cần phân biệt các dạng bệnh.', 'Theo dõi lá mới và mức độ lan rộng; xử lý lá bệnh theo hướng dẫn địa phương.', 'Tăng thông thoáng, thoát nước, dùng giống phù hợp.'),
'Mango___Anthracnose': ('Đốm nâu đen, có thể liên kết thành vùng cháy.', 'Nghi nấm Colletotrichum.', 'Kiểm tra cả chồi và quả; thu gom mô bệnh.', 'Tỉa tán hợp lý, giảm thời gian lá ẩm.'),
'Mango___Bacterial_canker': ('Vết sẫm, có thể góc cạnh hoặc nứt.', 'Nghi bệnh loét do vi khuẩn.', 'Tránh cắt tỉa khi lá ướt; xác nhận tác nhân trước khi xử lý.', 'Vệ sinh dụng cụ, hạn chế làm tổn thương cây.'),
'Mango___Cutting_weevil': ('Lá non có vết cắt hoặc khuyết bất thường.', 'Nghi bọ cắt lá.', 'Kiểm tra chồi non và côn trùng; thu gom lá bị cắt.', 'Theo dõi đợt ra lá non và quản lý dịch hại tổng hợp.'),
'Mango___Die_back': ('Lá khô, chồi hoặc cành có thể chết lùi.', 'Có thể liên quan nấm gây khô cành hoặc stress cây.', 'Kiểm tra cành, vỏ và rễ; nhờ chuyên gia xác định phạm vi cắt tỉa.', 'Tránh gây vết thương và duy trì sức khỏe cây.'),
'Mango___Gall_midge': ('U nhỏ hoặc điểm biến dạng trên lá.', 'Nghi côn trùng gây u lá.', 'Quan sát lá non và u lá; xác nhận sinh vật gây hại.', 'Theo dõi lứa lá mới, bảo tồn thiên địch.'),
'Mango___Powdery_mildew': ('Lớp bột trắng hoặc xám trên mô non.', 'Nghi nấm phấn trắng.', 'Kiểm tra thêm chồi và hoa; loại bỏ mô hư nặng nếu phù hợp.', 'Tạo độ thông thoáng, theo dõi giai đoạn ra hoa.'),
'Mango___Sooty_mould': ('Mảng đen giống bồ hóng trên mặt lá.', 'Nấm bề mặt thường liên quan dịch mật của côn trùng chích hút.', 'Kiểm tra rệp, bọ phấn và kiến; ưu tiên kiểm soát nguồn dịch mật.', 'Theo dõi côn trùng, bảo tồn thiên địch.'),
'Papaya___Anthracnose': ('Đốm nâu hoặc đen, mô có thể hoại tử.', 'Nghi nấm Colletotrichum.', 'Kiểm tra thêm quả và cuống; thu gom mô bệnh.', 'Giảm lá ẩm kéo dài và vệ sinh vườn.'),
'Papaya___Bacterial_spot': ('Đốm sẫm, đôi khi có quầng vàng hoặc dạng úng nước.', 'Nghi vi khuẩn; cần phân biệt đốm do nấm.', 'Hạn chế nước bắn, tránh thao tác trên cây ướt.', 'Dùng vật liệu trồng khỏe, vệ sinh dụng cụ.'),
'Papaya___Curl': ('Lá xoăn, biến dạng, có thể nhỏ lại.', 'Có thể do virus, côn trùng hoặc stress; nhãn ảnh không xác định tác nhân.', 'Kiểm tra mặt dưới lá và cây lân cận; xác nhận trước khi loại bỏ cây.', 'Theo dõi côn trùng môi giới, dùng cây giống khỏe.'),
'Papaya___Mealybug': ('Cụm sáp trắng, lá biến dạng hoặc có dịch mật.', 'Nghi rệp sáp.', 'Kiểm tra nách lá, mặt dưới lá; ưu tiên quản lý dịch hại tổng hợp.', 'Theo dõi kiến, bảo tồn thiên địch.'),
'Papaya___Mite_damage': ('Lá có chấm li ti, bạc màu hoặc biến dạng.', 'Nghi nhện hại.', 'Dùng kính lúp kiểm tra mặt dưới lá; phân biệt thiếu dinh dưỡng.', 'Theo dõi mật độ nhện và giảm stress cây.'),
'Papaya___Mosaic': ('Mảng xanh vàng xen kẽ, lá có thể biến dạng.', 'Nghi bệnh virus khảm; cần xác nhận.', 'Cách ly cây nghi nhiễm nếu khả thi; kiểm tra côn trùng môi giới.', 'Dùng cây giống sạch bệnh và vệ sinh dụng cụ.'),
'Papaya___Ringspot': ('Lá khảm, biến dạng; quả có thể có vết vòng.', 'Nghi virus đốm vòng đu đủ.', 'Kiểm tra cả quả và cuống; nhờ chuyên gia xác nhận.', 'Dùng giống khỏe, quản lý cây nguồn bệnh và côn trùng môi giới.'),
'Guava___Anthracnose': ('Đốm nâu sẫm, đôi khi lan thành mảng.', 'Nghi nấm Colletotrichum.', 'Kiểm tra thêm quả; thu gom mô bệnh và xác nhận tác nhân.', 'Giữ tán thoáng và tránh ẩm kéo dài.'),
'Guava___Canker': ('Vết hoại tử hoặc tổn thương dạng loét.', 'Nhãn loét không đủ để xác định tác nhân cụ thể.', 'Kiểm tra cả cành, quả và vết thương; lấy mẫu xác nhận.', 'Vệ sinh dụng cụ, hạn chế tổn thương và nước bắn.'),
'Guava___Dot': ('Các đốm nhỏ rải rác trên phiến lá.', 'Có nhiều nguyên nhân gây đốm lá; nhãn Dot không xác định tác nhân.', 'So sánh nhiều lá, kiểm tra mặt dưới; không tự chọn thuốc theo nhãn.', 'Theo dõi diễn biến, cải thiện thông thoáng và vệ sinh.'),
'Guava___Rust': ('Đốm hoặc ổ bào tử màu vàng cam, có thể xuất hiện trên mô non.', 'Nghi nấm gây gỉ sắt.', 'Kiểm tra chồi non và mặt dưới lá; xác nhận bệnh.', 'Theo dõi đợt ra lá mới, giảm ẩm kéo dài.'),
'Durian___Algal': ('Đốm tròn màu xanh xám, cam hoặc nâu.', 'Nghi tảo gây đốm rong.', 'Kiểm tra bề mặt nhiều lá và mức độ lan rộng.', 'Tỉa tán phù hợp, cải thiện ánh sáng và thông thoáng.'),
'Durian___Blight': ('Vùng lá cháy nâu, có thể lan nhanh.', 'Cháy lá có thể do nhiều tác nhân hoặc điều kiện bất lợi.', 'Kiểm tra rễ, cành và độ ẩm; xác nhận nguyên nhân trước xử lý.', 'Thoát nước, vệ sinh vườn và theo dõi cây.'),
'Durian___Colletotrichum': ('Vết đốm nâu hoặc hoại tử trên lá.', 'Nghi nấm thuộc chi Colletotrichum.', 'Kiểm tra nhiều lá, thu gom mô bệnh phù hợp.', 'Hạn chế lá ẩm lâu, giữ tán thoáng.'),
'Durian___Phomopsis': ('Đốm hoặc vùng mô lá hoại tử.', 'Nghi nấm thuộc nhóm Phomopsis; cần xét nghiệm phân biệt.', 'Kiểm tra thêm cành và chồi; vệ sinh dụng cụ.', 'Giảm vết thương và độ ẩm kéo dài.'),
'Durian___Rhizoctonia': ('Mảng cháy hoặc hoại tử, có thể liên kết trên lá.', 'Nghi nấm Rhizoctonia.', 'Kiểm tra mô bệnh và lá tiếp xúc nhau; xác nhận tác nhân.', 'Tăng thông thoáng và hạn chế ẩm kéo dài.'),
}
for c in ['Banana','Mango','Papaya','Guava','Durian']:
    DATA[c+'___healthy']=('Chưa thấy dấu hiệu bệnh thuộc các lớp được hỗ trợ.', 'Không xác định tác nhân bệnh từ dự đoán khỏe mạnh.', 'Tiếp tục theo dõi lá, tưới và bón phân phù hợp.', 'Kiểm tra định kỳ, giữ vệ sinh và chăm sóc cân đối.')

def details(label):
    return dict(zip(['Triệu chứng tham khảo','Nguyên nhân nghi ngờ','Hướng xử lý','Phòng ngừa'],DATA[label]))
