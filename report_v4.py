import io, os
from pathlib import Path
from xml.sax.saxutils import escape

def make_pdf(report,img,cam,model):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib import colors
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    candidates=[os.getenv('FRUIT_PDF_FONT',''),'/System/Library/Fonts/Supplemental/Arial.ttf','/Library/Fonts/Arial.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']
    font=next((p for p in candidates if p and Path(p).is_file()),None)
    if not font: raise RuntimeError('Cần font Arial hoặc đặt FRUIT_PDF_FONT tới font TTF hỗ trợ tiếng Việt.')
    pdfmetrics.registerFont(TTFont('FruitFont',font))
    normal=ParagraphStyle('Body',fontName='FruitFont',fontSize=10,leading=15,spaceAfter=7)
    title=ParagraphStyle('Title',parent=normal,fontSize=19,leading=25,textColor=colors.HexColor('#17643b'))
    out=io.BytesIO(); doc=SimpleDocTemplate(out,rightMargin=40,leftMargin=40,topMargin=35,bottomMargin=35)
    def para(t): return Paragraph(escape(str(t)),normal)
    story=[Paragraph('FruitDiseaseAI — Phiếu nhận diện',title),para(report['timestamp']),para(f"Gợi ý: {report['crop']} – {report['disease']}"),para(f"Điểm Ensemble: {report['score']:.2%}; đồng thuận: {report['label_agreement']}/{report['n_models']}"),para('Cần xác minh thêm.' if report['needs_review'] else 'Đạt ngưỡng sàng lọc; vẫn cần xác minh thực tế.')]
    def picture(im):
        im=im.copy(); im.thumbnail((900,900)); b=io.BytesIO(); im.save(b,format='PNG'); b.seek(0); w,h=im.size; scale=min(235/w,180/h); return Image(b,width=w*scale,height=h*scale)
    if cam is not None: story.append(Table([[picture(img),picture(cam)],[para('Ảnh đầu vào'),para('Grad-CAM: '+model)]],colWidths=[250,250]))
    else: story.append(picture(img))
    story.append(Spacer(1,12))
    for k,v in report['knowledge_reference'].items(): story.append(para(k+': '+v))
    story.append(para('Thông tin tham khảo, chưa được chuyên gia thẩm định. Softmax chưa hiệu chuẩn; Grad-CAM chỉ giải thích mô hình thành phần. Không dùng kết quả làm căn cứ duy nhất để xử lý cây.'))
    doc.build(story); return out.getvalue()
