import json
import csv, io, sqlite3
from report_v4 import make_pdf
from datetime import datetime
from knowledge_v3 import details, DATA
from pathlib import Path
import streamlit as st
from PIL import Image, ImageOps
from labels import CLASSES, CROPS, names, advice
from ensemble_predict import load_ensemble, predict_ensemble
from predict import predict
from gradcam import overlay

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='Hệ thống phân loại và phát hiện bệnh trên lá cây nông nghiệp', page_icon='🌿', layout='wide', initial_sidebar_state='collapsed')
st.markdown("""<style>
:root {color-scheme:light;}
.stApp, [data-testid="stAppViewContainer"] {background:#f5f2e9;color:#344831;}
.block-container {max-width:1200px;padding:2rem 3rem 4rem;}
[data-testid="stHeader"] {background:#f5f2e9;}
[data-testid="stSidebar"] {background:#eaece1;border-right:1px solid #d9ddce;}
.stApp h1,.stApp h2,.stApp h3 {color:#344831;letter-spacing:-.035em;}
.stApp p,.stApp label {color:#46533e;}
[data-testid="stMetric"] {background:#fbfaf5;border:1px solid #e1dfd3;border-radius:18px;padding:20px;}
[data-testid="stMetricValue"] {color:#536344;font-weight:650;}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:20px;background:#faf9f4;border-color:#dedfd2;}
.stButton button,.stDownloadButton button {border-radius:999px;font-weight:600;min-height:44px;border:1px solid #c9cebe;background:#faf9f4;color:#344831;}
.stButton button[kind="primary"] {background:#536344;color:#fff;border-color:#536344;}
.stButton button[kind="primary"] p {color:#fff;}
.stButton button:hover,.stDownloadButton button:hover {border-color:#536344;background:#e7ebdf;}
.stButton button[kind="primary"]:hover {background:#394a32;color:white;}
[data-testid="stFileUploaderDropzone"] {background:#faf9f5;border:1px dashed #a5b198;border-radius:22px;padding:30px;}
.hero {padding:30px 0 16px;}
.hero h1 {font-family:Georgia,serif;font-size:clamp(36px,4.6vw,66px);font-weight:400;line-height:1.08;letter-spacing:-2px;color:#344831;margin:20px 0;}
.hero h1 em {color:#768467;font-weight:400;}
.hero p {font-size:17px;line-height:1.65;color:#536344;max-width:550px;}
.eyebrow,.section-kicker {font-size:11px;letter-spacing:2px;font-weight:700;color:#667553;}
.project-title {font-size:16px;line-height:1.55;color:#344831;font-weight:600;border-left:2px solid #a9b49a;padding-left:15px;margin:24px 0;}
.empty-panel {background:#faf9f5;border:1px dashed #b6c2a9;border-radius:24px;padding:42px;text-align:center;color:#536344;}
.result-banner {background:#e3ead9;border-left:4px solid #536344;padding:20px;border-radius:16px;}
.result-banner.review {background:#fff4dc;border-color:#b7791f;}
.result-banner h2 {color:#344831;margin:6px 0;}
[data-testid="stImage"] img {border-radius:18px;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:7px;border-radius:9px;}
[data-testid="stProgress"] [role="progressbar"] > div {background:#536344;}
hr {border-color:#d5d9cc!important;}
@media(max-width:700px){.block-container{padding:1.5rem 1rem}.hero{padding:12px 0}.hero h1{letter-spacing:-1px}}
</style>""",unsafe_allow_html=True)
from html import escape

def preview(image):
    return ImageOps.pad(image.convert("RGB"), (520, 360), color="#f5f2e9")

def knowledge_cards(label):
    for col, (heading, value) in zip(st.columns(2)*2, details(label).items()):
        with col:
            with st.container(border=True):
                st.markdown(f"**{heading}**")
                st.write(value)

@st.cache_resource
def bundle_for(signature):
    return load_ensemble()
config = ROOT / 'results/ensemble/config.json'
if not config.exists():
    st.error('Thiếu results/ensemble/config.json'); st.stop()
cfg = json.loads(config.read_text())
with st.sidebar:
    st.markdown('### 🌿 FruitDiseaseAI')
    st.caption('BOTANICAL MINIMAL · FRUITDISEASEAI')
    st.divider()
    st.header('Cấu hình nhận diện')
    mode = st.radio('Chế độ', ['Tự động', 'Biết trước loại cây'])
    chosen = st.selectbox('Loại cây', list(CROPS), format_func=lambda k:CROPS[k][0]) if mode != 'Tự động' else None
    threshold = st.slider('Ngưỡng điểm sàng lọc', .3, .95, .7)
    st.caption('Điểm chưa hiệu chuẩn; không bảo đảm phát hiện ảnh ngoài phạm vi.')
    for key, w in zip(cfg['models'], cfg['weights']): st.write(f'{key}: {w:.0%}')
paths = [ROOT/'models'/f'{k}.pth' for k in cfg['models']]
if not all(p.is_file() for p in paths):
    st.error('Thiếu checkpoint mô hình'); st.stop()
metric_file=ROOT/'results/ensemble/comparison.csv'
metrics={}
if metric_file.exists():
    with metric_file.open(encoding='utf-8-sig') as fh:
        metrics=next((r for r in csv.DictReader(fh) if r['split']=='test' and r['model']=='ensemble'),{})
PAGES=['Trang chủ','Nhận diện','Thư viện bệnh','Lịch sử','Đánh giá']
if 'botanical_page' not in st.session_state: st.session_state.botanical_page='Trang chủ'
def navigate(page): st.session_state.botanical_page=page
brand,*nav=st.columns([1.55,1,1,1.2,1,1])
brand.markdown('### FruitDiseaseAI.')
for col,name in zip(nav,PAGES):
    col.button(name,key='nav_'+name,type='primary' if st.session_state.botanical_page==name else 'secondary',width='stretch',on_click=navigate,args=(name,))
page=st.session_state.botanical_page
st.divider()
assert set(DATA)==set(CLASSES), 'Sai danh sach co so kien thuc'
DB = ROOT/'results'/'diagnosis_history.sqlite3'
DB.parent.mkdir(parents=True,exist_ok=True)
def db_query(sql, params=()):
    with sqlite3.connect(DB) as conn:
        return conn.execute(sql,params).fetchall()
db_query('CREATE TABLE IF NOT EXISTS diagnosis (id INTEGER PRIMARY KEY, payload TEXT NOT NULL)')
def sample_images():
    folder=ROOT/'FruitDisease_Test_50'
    found={}
    if (folder/'answer_key.csv').is_file():
        with (folder/'answer_key.csv').open(encoding='utf-8-sig',newline='') as f:
            for row in csv.reader(f):
                if len(row)>=4 and row[3].strip() in CLASSES:
                    path=folder/row[0].strip()
                    if path.with_suffix('.png').is_file(): path=path.with_suffix('.png')
                    if path.is_file(): found.setdefault(row[3].strip(),path)
    return found

def crop_image(code,examples):
    path=examples.get(code+'___healthy') or next((v for k,v in examples.items() if k.startswith(code+'___')),None)
    if path:
        with Image.open(path) as im: st.image(preview(im),width='stretch')

if page=='Trang chủ':
    left,right=st.columns([1.15,1],gap='large')
    with left:
        st.markdown('<div class="hero"><div class="eyebrow">NÔNG NGHIỆP &amp; TRÍ TUỆ NHÂN TẠO</div><h1>Hiểu chiếc lá.<br><em>Bảo vệ cây trồng.</em></h1><div class="project-title">Hệ thống phân loại và phát hiện bệnh trên lá cây nông nghiệp</div><p>Phân tích ảnh lá, khám phá triệu chứng và tìm hiểu hướng chăm sóc cây trồng với sự hỗ trợ của AI.</p></div>',unsafe_allow_html=True)
        st.button('Bắt đầu phân tích',type='primary',width='stretch',on_click=navigate,args=('Nhận diện',))
    with right:
        examples=sample_images()
        hero_path=examples.get('Mango___healthy') or examples.get('Banana___healthy') or next(iter(examples.values()),None)
        if hero_path:
            with Image.open(hero_path) as im:
                st.image(ImageOps.contain(im.convert('RGB'),(650,680)),width='stretch')
            st.caption('Ảnh lá cây từ bộ dữ liệu kiểm thử')
        else:
            st.markdown('<div class="empty-panel">BOTANICAL / AI<br><br>Khám phá sức khỏe lá cây</div>',unsafe_allow_html=True)
    st.divider()
    a,b,c,d=st.columns(4)
    a.metric('Cây trồng hỗ trợ',len(CROPS)); b.metric('Lớp phân loại',len(CLASSES)); c.metric('Độ chính xác Test',f"{float(metrics['joint_accuracy']):.2%}" if metrics else '—'); d.metric('Ảnh dữ liệu','13.791')
    st.caption('Độ chính xác trên tập Test hiện có, không phải cam kết đối với ảnh thực địa.')
    st.markdown('<div class="section-kicker">01 / THƯ VIỆN THỰC VẬT</div>',unsafe_allow_html=True)
    st.subheader('Khám phá cây trồng')
    examples=sample_images()
    for col,(code,(name,ds)) in zip(st.columns(5),CROPS.items()):
        with col:
            with st.container(border=True):
                crop_image(code,examples)
                st.markdown(f'**{name}**');st.caption(f'{len(ds)} lớp phân loại')
                def open_crop(code):
                    st.session_state['library_crop']=code
                    navigate('Thư viện bệnh')
                st.button('Tra cứu →',key='home_'+code,width='stretch',on_click=open_crop,args=(code,))
    st.divider()
    st.markdown('<div class="section-kicker">02 / BẮT ĐẦU</div>',unsafe_allow_html=True)
    st.subheader('Quy trình sử dụng')
    for col,(title,desc) in zip(st.columns(3),[('01 · Chọn ảnh','Tải ảnh lá hoặc chụp bằng camera.'),('02 · Phân tích AI','Kết hợp ba mô hình và kiểm tra đồng thuận.'),('03 · Xem kết quả','Tra cứu thông tin và tải báo cáo.')]):
        with col:
            with st.container(border=True): st.markdown('**'+title+'**');st.write(desc)
    st.caption('Hệ thống hỗ trợ sàng lọc, không thay thế chuyên gia bảo vệ thực vật.')
elif page == 'Nhận diện':
    st.title('Phân tích sức khỏe lá cây')
    st.caption('01 / TẢI ẢNH & PHÂN TÍCH')
    st.caption('Chọn ảnh rõ nét, đủ sáng, ưu tiên một lá trong khung hình.')
    source=st.radio('Nguồn ảnh',['Tải ảnh','Camera','Ảnh mẫu'],horizontal=True)
    if source=='Ảnh mẫu':
        folder=ROOT/'FruitDisease_Test_50'
        samples=sorted(p for p in folder.rglob('*') if p.suffix.lower() in ('.png','.jpg','.jpeg') and (p.suffix.lower()=='.png' or not p.with_suffix('.png').exists()))
        f=st.selectbox('Ảnh kiểm thử',samples,format_func=lambda p:str(p.relative_to(folder))) if samples else None
        st.caption('Ảnh từ tập Test hiện có, không phải ảnh thực địa độc lập.')
    else:
        f=st.file_uploader('Chọn ảnh lá',type=['png','jpg','jpeg','webp']) if source=='Tải ảnh' else st.camera_input('Chụp ảnh lá')
    if not f:
        st.markdown('<div class="empty-panel"><strong>Sẵn sàng phân tích lá cây</strong><p>Tải ảnh, dùng camera hoặc chọn ảnh mẫu để bắt đầu.</p><p>01 · Chọn ảnh &nbsp; → &nbsp; 02 · AI phân tích &nbsp; → &nbsp; 03 · Xem kết quả</p></div>',unsafe_allow_html=True)
        st.markdown('### Phạm vi hỗ trợ')
        for col, (code,(name,ds)) in zip(st.columns(5),CROPS.items()):
            col.metric(name, f'{len(ds)} lớp')
    if f:
        try:
            img=ImageOps.exif_transpose(Image.open(f)).convert('RGB')
            bundle=bundle_for(tuple(p.stat().st_mtime_ns for p in [config,*paths]))
            probs,info=predict_ensemble(bundle,img)
        except Exception as e:
            st.error(f'Không thể phân tích ảnh: {e}'); st.stop()
        allowed=[i for i,l in enumerate(CLASSES) if chosen is None or l.split('___')[0]==chosen]
        ranked=sorted(allowed,key=lambda i:float(probs[i]),reverse=True)
        idx=ranked[0]; label=CLASSES[idx]; crop,disease=names(label)
        score=float(probs[idx]); crop_mass=sum(float(probs[i]) for i in allowed)
        votes=sum(l==label for _,l,_ in info['individual']); n=info['n_models']
        crop_votes=sum(l.split('___')[0]==label.split('___')[0] for _,l,_ in info['individual'])
        uncertain=score<threshold or votes<n
        if chosen is not None:
            st.info(f'Giới hạn theo cây do người dùng chọn. Tổng điểm gốc của nhóm: {crop_mass:.2%}. Không phải xác nhận cây.')
        st.markdown(f'<div class="result-banner {"review" if uncertain else ""}"><div class="section-kicker">02 / KẾT QUẢ SÀNG LỌC</div><h2>{escape(crop)} · {escape(disease)}</h2></div>',unsafe_allow_html=True)
        x,y,z=st.columns([1,1,0.85]); x.image(preview(img),caption='Ảnh đầu vào',width='stretch')
        # Explain selected class using the fine-tuned constituent, not the ensemble.
        key,m,ck=next((item for item in bundle[0] if item[0]=='efficientnet_final'),bundle[0][0])
        cam=None
        try:
            tensor,_=predict(m,ck,img)
            cam=overlay(m,tensor,idx,img)
            y.image(preview(cam),caption=f'Grad-CAM: {key}, lớp {crop} – {disease}',width='stretch')
        except Exception as e: y.warning(f'Không tạo được Grad-CAM: {e}')
        with z:
            st.metric('Điểm Ensemble gốc',f'{score:.2%}')
            st.metric('Đồng thuận nhãn',f'{votes}/{n}')
            st.metric('Đồng thuận cây',f'{crop_votes}/{n}')
        st.caption('Grad-CAM: đỏ / vàng = ảnh hưởng mạnh hơn; xanh = thấp hơn. Không phải ranh giới bệnh.')
        if uncertain: st.warning('Cần xác minh thêm. Không nên xử lý bệnh chỉ dựa trên kết quả này.')
        else: st.success('Các mô hình đồng thuận và đạt ngưỡng sàng lọc; vẫn cần kiểm tra thực tế.')
        st.subheader('Top 3 trong phạm vi lựa chọn')
        for i in ranked[:3]:
            st.write(f'{" – ".join(names(CLASSES[i]))}: {float(probs[i]):.2%}'); st.progress(float(probs[i]))
        with st.expander('Chi tiết dự đoán từng mô hình (không giới hạn cây)'):
            st.table([{'Mô hình':k,'Dự đoán':' – '.join(names(l)),'Điểm':f'{s:.2%}'} for k,l,s in info['individual']])
        st.markdown('**03 / CHĂM SÓC & PHÒNG NGỪA**')
        st.subheader('Hướng xử lý tham khảo')
        if uncertain: st.write('Chụp thêm ảnh nhiều lá, kiểm tra loại cây và triệu chứng; nhờ cán bộ bảo vệ thực vật xác nhận trước khi điều trị.')
        else: st.write('Thông tin tham khảo cho nhãn dự đoán, không thay thế xác nhận thực địa.')
        with st.expander('Triệu chứng, nguyên nhân, xử lý và phòng ngừa', expanded=not uncertain):
            if uncertain: st.caption('Chỉ dùng để đối chiếu triệu chứng, chưa nên áp dụng điều trị.')
            knowledge_cards(label)
        st.caption('Grad-CAM giải thích một mô hình thành phần, không phải toàn bộ Ensemble. Điểm Softmax và đồng thuận không bảo đảm đúng.')
        report={'label':label,'crop':crop,'disease':disease,'score':score,'label_agreement':votes,'crop_agreement':crop_votes,'n_models':n,'manual_crop':chosen,'needs_review':uncertain,'individual':info['individual']}
        report['knowledge_reference']=details(label)
        report['timestamp']=datetime.now().isoformat(timespec='seconds')
        save_col,pdf_col,json_col=st.columns(3)
        if save_col.button('Lưu vào lịch sử',type='primary',width='stretch'):
            db_query('INSERT INTO diagnosis(payload) VALUES (?)',(json.dumps(report,ensure_ascii=False),))
            st.success('Đã lưu vào SQLite.')
        try:
            pdf_col.download_button('Tải báo cáo PDF',make_pdf(report,img,cam,key),file_name='diagnosis.pdf',mime='application/pdf')
        except Exception as e: st.warning(f'Chưa tạo được PDF: {e}')
        json_col.download_button('Tải kết quả JSON',json.dumps(report,ensure_ascii=False,indent=2),file_name='diagnosis.json',mime='application/json')
elif page == 'Đánh giá':
    import pandas as pd
    import matplotlib.pyplot as plt
    st.subheader('Hiệu năng mô hình')
    a,b,c,d=st.columns(4)
    a.metric('Tổng ảnh', '13.791'); b.metric('Huấn luyện','9.663'); c.metric('Validation','2.059'); d.metric('Test','2.069')
    p=ROOT/'results/ensemble/comparison.csv'
    if p.exists():
        df=pd.read_csv(p)
        mn={'mobilenet':'MobileNetV2','efficientnet':'EfficientNetV2-S','efficientnet_final':'Fine-tuning','ensemble':'Ensemble'}
        cols=['joint_accuracy','crop_accuracy','macro_f1']
        labels=['Joint Accuracy','Crop Accuracy','Macro F1']
        test=df[df['split']=='test'].copy()
        test['model']=test['model'].map(mn)
        fig,ax=plt.subplots(figsize=(10,4))
        (test.set_index('model')[cols]*100).set_axis(labels,axis=1).plot.bar(ax=ax,color=['#536344','#77968c','#b89b65'],rot=0)
        ax.set_ylim(0,100);ax.set_xlabel('');ax.set_ylabel('%');ax.grid(axis='y',alpha=.16);ax.legend(loc='lower right')
        for bars in ax.containers: ax.bar_label(bars,fmt='%.2f',padding=-13,color='white',fontsize=8)
        fig.tight_layout();st.pyplot(fig);plt.close(fig)
        df['model']=df['model'].map(mn)
        for c in cols: df[c]=df[c].map(lambda x:f'{x:.2%}')
        df['split']=df['split'].map({'val':'Validation','test':'Test'})
        st.dataframe(df.rename(columns={**dict(zip(cols,labels)), 'split':'Tập dữ liệu','model':'Mô hình'}),hide_index=True,width='stretch')
    st.caption('Kết quả tập Test hiện có; không đại diện cho ảnh thực địa độc lập.')
    for filename,title in [('confusion_matrix.png','Ma trận nhầm lẫn'),('training_loss.png','Đường cong Loss')]:
        p=ROOT/'results/efficientnet_final'/filename
        if p.exists():
            with st.expander(title+' · Fine-tuning'): st.image(str(p),width='stretch')
elif page == 'Lịch sử':
    st.subheader('Nhật ký phân tích')
    st.caption('Lịch sử lưu trên máy chủ cục bộ; mọi người dùng chung ứng dụng có thể xem. Không lưu ảnh.')
    records=[json.loads(r[0]) for r in db_query('SELECT payload FROM diagnosis ORDER BY id DESC')]
    if records:
        h1,h2=st.columns(2)
        crop_filter=h1.selectbox('Lọc loại cây',['Tất cả']+[v[0] for v in CROPS.values()])
        query=h2.text_input('Tìm tên bệnh')
        shown=[r for r in records if (crop_filter=='Tất cả' or r['crop']==crop_filter) and query.casefold() in r['disease'].casefold()]
        st.caption(f'Hiển thị {len(shown)}/{len(records)} lượt; nút tải xuất toàn bộ lịch sử.')
        st.dataframe([{'Thời gian':r['timestamp'],'Cây':r['crop'],'Nhãn':r['disease'],'Điểm':f"{r['score']:.6%}" if r['score']<.0001 else f"{r['score']:.2%}",'Cần xác minh':'Có' if r['needs_review'] else 'Không'} for r in shown],width='stretch',hide_index=True)
        st.download_button('Tải toàn bộ lịch sử JSON',json.dumps(records,ensure_ascii=False,indent=2),file_name='history.json',mime='application/json')
        buf=io.StringIO(); fields=['timestamp','crop','disease','score','needs_review']; writer=csv.DictWriter(buf,fieldnames=fields,extrasaction='ignore'); writer.writeheader(); writer.writerows(records)
        st.download_button('Tải lịch sử CSV',buf.getvalue().encode('utf-8-sig'),file_name='history.csv',mime='text/csv')
        if st.checkbox('Xác nhận xóa toàn bộ lịch sử') and st.button('Xóa lịch sử'): db_query('DELETE FROM diagnosis'); st.rerun()
    else: st.info('Chưa có kết quả được lưu.')
elif page == 'Thư viện bệnh':
    st.subheader('Thư viện sức khỏe cây trồng')
    st.caption('30 lớp phân loại · thông tin tham khảo, chưa được chuyên gia thẩm định.')
    folder=ROOT/'FruitDisease_Test_50'
    examples={}
    if (folder/'answer_key.csv').exists():
        with (folder/'answer_key.csv').open(encoding='utf-8-sig',newline='') as f:
            for row in csv.reader(f):
                if len(row)>=4 and row[3].strip() in CLASSES:
                    path=folder/row[0].strip()
                    if path.with_suffix('.png').is_file(): path=path.with_suffix('.png')
                    if path.is_file(): examples.setdefault(row[3].strip(),path)
    st.caption('Ảnh minh họa lấy từ bộ Test 50 ảnh, theo nhãn dataset.')
    cols=st.columns(5)
    for col,(code,(name,ds)) in zip(cols,CROPS.items()):
        with col:
            with st.container(border=True):
                path=examples.get(code+'___healthy') or next((v for k,v in examples.items() if k.startswith(code+'___')),None)
                if path:
                    with Image.open(path) as im: st.image(preview(im),width='stretch')
                st.markdown(f'**{name}**')
                st.caption(f'{len(ds)} lớp')
                def select_crop(code): st.session_state['library_crop']=code
                st.button('Tra cứu',key='crop_'+code,width='stretch',on_click=select_crop,args=(code,))
    a,b=st.columns(2)
    selected=a.selectbox('Loại cây',['Tất cả']+list(CROPS),format_func=lambda k:CROPS[k][0] if k in CROPS else k,key='library_crop')
    q=b.text_input('Tìm tên bệnh hoặc triệu chứng')
    matches=[l for l in CLASSES if (selected=='Tất cả' or l.split('___')[0]==selected) and q.casefold() in (' '.join(names(l))+' '+' '.join(details(l).values())).casefold()]
    st.caption(f'{len(matches)} lớp phù hợp')
    if matches:
        label=st.selectbox('Chọn lớp để xem chi tiết',matches,format_func=lambda l:' – '.join(names(l)))
        left,right=st.columns([1,2])
        with left:
            if label in examples:
                with Image.open(examples[label]) as im: st.image(preview(im),width='stretch')
                st.caption('Ảnh mẫu theo nhãn dataset')
            else: st.info('Chưa có ảnh mẫu cho lớp này.')
        with right:
            st.subheader(' – '.join(names(label)))
            knowledge_cards(label)
    else: st.info('Không tìm thấy lớp phù hợp.')
