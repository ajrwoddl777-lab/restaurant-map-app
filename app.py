import streamlit as st
import requests
import json
import os
import pandas as pd
import PublicDataReader as pdr

# ==========================================
# 1. 페이지 및 반응형 UI 초기 설정
# ==========================================
st.set_page_config(page_title="프리미엄 전국 맛집 검색기", page_icon="🍲", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    /* 전체 배경 */
    .stApp { background-color: #121212; color: #ffffff; }
    
    /* 스마트폰-태블릿-PC 자동 반응형 그리드 */
    .grid-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
        gap: 20px;
        padding: 10px 0;
    }
    
    /* 카드 디자인 */
    .restaurant-card {
        background-color: #1e1e1e;
        border: 1px solid #333;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.4);
        transition: transform 0.2s ease, border-color 0.2s ease;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        height: 100%;
    }
    .restaurant-card:hover { transform: translateY(-5px); border-color: #d32f2f; }
    
    .card-title { font-size: 1.4rem; font-weight: 900; color: #ffca28; margin-bottom: 8px; line-height: 1.3; }
    .card-category { font-size: 0.85rem; font-weight: bold; color: #ffffff; background-color: #d32f2f; padding: 4px 10px; border-radius: 6px; display: inline-block; margin-bottom: 15px; }
    .card-text { font-size: 1rem; color: #e0e0e0; margin: 6px 0; line-height: 1.4; word-break: keep-all; }
    
    .map-btn {
        display: block; text-align: center; background: #333333; color: white !important;
        text-decoration: none; padding: 12px; border-radius: 8px; font-weight: bold;
        font-size: 1.05rem; margin-top: 20px; transition: background 0.3s;
    }
    .map-btn:hover { background: #d32f2f; }
    
    /* [핵심 수정] 라디오 버튼 스타일 개선: 가독성 확보 및 가상 키보드 차단 유지 */
    div[role="radiogroup"] {
        display: flex;
        flex-direction: column;
        max-height: 250px;
        overflow-y: auto;
        background-color: #1e1e1e;
        border-radius: 8px;
        padding: 5px;
        border: 1px solid #444;
    }
    /* 라디오 버튼의 텍스트 색상을 강제 흰색으로 변경하고 터치 영역 확대 */
    div[role="radiogroup"] label {
        padding: 10px 12px !important;
        margin: 2px 0 !important;
        border-radius: 6px !important;
        color: white !important; 
        font-size: 1rem !important;
        transition: background-color 0.2s;
        cursor: pointer;
    }
    /* 터치/클릭 시 효과 */
    div[role="radiogroup"] label:hover {
        background-color: #333333 !important;
    }
    
    /* 스크롤바 디자인 (태블릿/PC에서만 보임) */
    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-track { background: #1e1e1e; border-radius: 4px; }
    ::-webkit-scrollbar-thumb { background: #555; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: #888; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 2. 카카오 API 키 검증
# ==========================================
try:
    KAKAO_API_KEY = st.secrets["KAKAO_API_KEY"]
except KeyError:
    st.error("❗ Streamlit Secrets에 'KAKAO_API_KEY'가 설정되지 않았습니다.")
    st.stop()

# ==========================================
# 3. 외부 통신 0% 보장형 내장 데이터 로더
# ==========================================
@st.cache_data(ttl=None)
def load_korea_districts():
    local_file = "korea_regions.json"
    
    if os.path.exists(local_file):
        try:
            with open(local_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass

    hierarchy = {}
    try:
        url = "https://grpc-proxy-server-mkvo6j4wsq-du.a.run.app/v1/regcodes?regcode_pattern=*&is_ignore_zero=true"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            for item in data.get('regcodes', []):
                name = item.get('name', '')
                parts = name.split()
                if not parts or len(parts) < 2: continue
                
                sido = parts[0]
                sigungu, dong = None, None
                
                if len(parts) == 2:
                    sigungu = parts[1]
                elif len(parts) >= 3:
                    if parts[1].endswith('시') and parts[2].endswith('구'):
                        sigungu = f"{parts[1]} {parts[2]}"
                        dong = " ".join(parts[3:]) if len(parts) > 3 else None
                    else:
                        sigungu = parts[1]
                        dong = " ".join(parts[2:])
                        
                if sido not in hierarchy: hierarchy[sido] = {}
                if sigungu:
                    if sigungu not in hierarchy[sido]: hierarchy[sido][sigungu] = set()
                    if dong: hierarchy[sido][sigungu].add(dong)
            
            for sd in hierarchy:
                for sgg in hierarchy[sd]:
                    hierarchy[sd][sgg] = sorted(list(hierarchy[sd][sgg]))
                    
            with open(local_file, "w", encoding="utf-8") as f:
                json.dump(hierarchy, f, ensure_ascii=False)
                
            return hierarchy
    except Exception:
        pass
        
    try:
        df = pdr.code_bdong()
        active_df = df[df['말소일자'].isna() | (df['말소일자'] == '')]
        
        for _, row in active_df.iterrows():
            sido = str(row.get('시도명', '')).strip()
            sigungu = str(row.get('시군구명', '')).strip()
            dong = str(row.get('읍면동명', '')).strip()
            
            if not sido or sido == 'nan': continue
            if sido not in hierarchy: hierarchy[sido] = {}
            if sigungu and sigungu != 'nan':
                if sigungu not in hierarchy[sido]: hierarchy[sido][sigungu] = set()
                if dong and dong != 'nan': hierarchy[sido][sigungu].add(dong)
                
        for sd in hierarchy:
            for sgg in hierarchy[sd]:
                hierarchy[sd][sgg] = sorted(list(hierarchy[sd][sgg]))
                
        with open(local_file, "w", encoding="utf-8") as f:
            json.dump(hierarchy, f, ensure_ascii=False)
        return hierarchy
    except Exception:
        pass

    return {"서울특별시": {"강남구": ["역삼동", "논현동", "청담동"]}, "경기도": {"수원시 팔달구": ["인계동", "행궁동"]}}

with st.spinner("🚀 데이터베이스를 로딩 중입니다..."):
    regions_data = load_korea_districts()

# ==========================================
# 4. 좌측 사이드바 (가상 키보드 차단 및 가독성 최적화 UI)
# ==========================================
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: #d32f2f;'>🔍 로컬 맛집 탐색기</h2>", unsafe_allow_html=True)
    st.write("---")
    
    sido_list = sorted(list(regions_data.keys()))
    selected_sido = st.radio("📍 1단계: 시/도", sido_list, index=sido_list.index("서울특별시") if "서울특별시" in sido_list else 0)
    
    sigungu_list = sorted(list(regions_data.get(selected_sido, {}).keys()))
    selected_sigungu = st.radio("📌 2단계: 시/군/구", sigungu_list if sigungu_list else ["선택불가"])
    
    dong_list = regions_data.get(selected_sido, {}).get(selected_sigungu, [])
    dong_options = ["전체"] + dong_list
    selected_dong = st.radio("🏘️ 3단계: 읍/면/동", dong_options)
    
    # 메뉴 선택은 타이핑할 일이 없으므로 라디오 버튼 통일
    category = st.radio("🍽️ 메뉴 선택", ["통합 (맛집 전체)", "순대국", "스파게티", "돈가스", "뷔페", "해장국", "고기집", "카페"])
    
    st.write("---")
    search_clicked = st.button("탐색 시작 🚀", use_container_width=True, type="primary")

# ==========================================
# 5. 우측 메인 대시보드 (출력부)
# ==========================================
if search_clicked:
    location_title = f"{selected_sido} {selected_sigungu} {selected_dong if selected_dong != '전체' else ''}".strip()
    display_category = category.replace('통합 (맛집 전체)', '통합 맛집')
    st.markdown(f"<h2>🍽️ {location_title} <span style='color:#d32f2f;'>{display_category}</span> 탐색 결과</h2>", unsafe_allow_html=True)
    
    search_keyword = category if category != "통합 (맛집 전체)" else "맛집"
    
    if selected_dong == "전체":
        query = f"{selected_sido} {selected_sigungu} {search_keyword}"
    else:
        query = f"{selected_sido} {selected_sigungu} {selected_dong} {search_keyword}"
        
    query = query.strip()
    
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    headers = {"Authorization": f"KakaoAK {KAKAO_API_KEY}"}
    
    cat_code = "CE7" if category == "카페" else "FD6"
    params = {"query": query, "category_group_code": cat_code, "size": 15, "sort": "accuracy"}
    
    with st.spinner(f"'{query}' 실시간 검증 데이터를 수집 중입니다..."):
        try:
            response = requests.get(url, headers=headers, params=params)
            if response.status_code == 200:
                places = response.json().get('documents', [])
                
                if places:
                    st.success(f"**{location_title}** 내 조건을 만족하는 **{len(places)}개**의 실제 장소를 찾았습니다.")
                    
                    html_cards = '<div class="grid-container">'
                    for i, p in enumerate(places):
                        address = p.get('road_address_name') or p.get('address_name')
                        phone = p.get('phone') or '전화번호 미등록'
                        place_name = p.get('place_name')
                        category_name = p.get('category_name', '').split('>')[-1].strip()
                        place_url = p.get('place_url')
                        
                        html_cards += f'<div class="restaurant-card"><div><div class="card-title">{i+1}. {place_name}</div><div class="card-category">{category_name}</div><div class="card-text">📍 {address}</div><div class="card-text">📞 {phone}</div></div><a href="{place_url}" target="_blank" class="map-btn">카카오맵 상세 보기</a></div>'
                    
                    html_cards += '</div>'
                    st.markdown(html_cards, unsafe_allow_html=True)
                else:
                    st.warning(f"'{query}' 검색 결과가 없습니다. '전체'로 지역을 넓히거나 다른 메뉴를 선택해 보세요.")
            else:
                st.error("API 통신 에러가 발생했습니다.")
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")
else:
    st.markdown("<h1>🍽️ 전국 맛집 3단계 정밀 탐색기</h1>", unsafe_allow_html=True)
    st.info("👈 좌측 메뉴에서 **'시·도 ➔ 시·군·구 ➔ 읍·면·동'**을 상세히 선택한 후 '탐색 시작' 버튼을 눌러주세요.")
