import streamlit as st
import requests
import time

# ==========================================
# 1. 페이지 및 반응형 UI 초기 설정
# ==========================================
st.set_page_config(page_title="프리미엄 전국 맛집 검색기", page_icon="🍲", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .stApp { background-color: #121212; color: #ffffff; }
    .grid-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
        gap: 20px;
        padding: 10px 0;
    }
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
# 3. 전국 3단계 행정구역 강력한 실시간 로드 (재시도 로직 추가)
# ==========================================
@st.cache_data(ttl=604800)  # 1주일(604800초) 동안 데이터 캐싱
def load_korea_districts():
    hierarchy = {}
    url = "https://grpc-proxy-server-mkvo6j4wsq-du.a.run.app/v1/regcodes?regcode_pattern=*&is_ignore_zero=true"
    
    # 서버 응답 지연에 대비한 3회 재시도 및 20초 대기 로직 적용
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=20)
            if response.status_code == 200:
                data = response.json()
                for item in data.get('regcodes', []):
                    name = item.get('name', '')
                    parts = name.split()
                    if not parts or len(parts) < 2: continue
                    
                    sido = parts[0]
                    sigungu, dong = None, None
                    
                    # 3단계 파싱 로직 (대도시 일반구 완벽 분리)
                    if len(parts) == 2:
                        sigungu = parts[1]
                    elif len(parts) >= 3:
                        if parts[1].endswith('시') and parts[2].endswith('구'):
                            sigungu = f"{parts[1]} {parts[2]}"
                            if len(parts) > 3:
                                dong = " ".join(parts[3:])
                        else:
                            sigungu = parts[1]
                            dong = " ".join(parts[2:])
                            
                    # 딕셔너리 구조에 데이터 적재
                    if sido not in hierarchy:
                        hierarchy[sido] = {}
                    if sigungu:
                        if sigungu not in hierarchy[sido]:
                            hierarchy[sido][sigungu] = set()
                        if dong:
                            hierarchy[sido][sigungu].add(dong)
                            
                # Set을 정렬된 List로 변환
                for sd, sgg_dict in hierarchy.items():
                    for sgg, d_set in sgg_dict.items():
                        hierarchy[sd][sgg] = sorted(list(d_set))
                
                return hierarchy
        except Exception:
            time.sleep(1) # 실패 시 1초 대기 후 재시도
            
    # 3번 모두 실패할 최악의 경우에만 작동하는 폴백
    return {
        "서버 통신 지연": {
            "새로고침을": ["눌러주세요"]
        }
    }

# 첫 접속 시 3,500개 데이터를 가져오는 동안 표시될 안내 문구
with st.spinner("🚀 대한민국 전체 읍·면·동 행정구역 데이터를 100% 로딩 중입니다. (최초 1회만 약 3~5초 소요)"):
    regions_data = load_korea_districts()

# 만약 통신 지연이 떴다면 앱 작동을 멈추고 새로고침 유도
if "서버 통신 지연" in regions_data:
    st.error("❗ 공공데이터 서버가 혼잡하여 지역 정보를 가져오지 못했습니다. 키보드 [F5]나 새로고침 버튼을 눌러주세요.")
    st.stop()

# ==========================================
# 4. 좌측 사이드바 (3단계 제어부)
# ==========================================
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: #d32f2f;'>🔍 로컬 맛집 탐색기</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #888; font-size: 0.85rem;'>전국 읍·면·동 100% 정밀 탐색</p>", unsafe_allow_html=True)
    st.write("---")
    
    # 1단계: 시/도
    sido_list = sorted(list(regions_data.keys()))
    selected_sido = st.selectbox("📍 1단계: 시/도", sido_list)
    
    # 2단계: 시/군/구
    sigungu_list = sorted(list(regions_data.get(selected_sido, {}).keys()))
    selected_sigungu = st.selectbox("📌 2단계: 시/군/구", sigungu_list if sigungu_list else ["선택불가"])
    
    # 3단계: 읍/면/동
    dong_list = regions_data.get(selected_sido, {}).get(selected_sigungu, [])
    dong_options = ["전체"] + dong_list
    selected_dong = st.selectbox("🏘️ 3단계: 읍/면/동", dong_options)
    
    # 4단계: 카테고리 필터
    category = st.selectbox("🍽️ 메뉴 선택", ["통합 (맛집 전체)", "순대국", "스파게티", "돈가스", "뷔페", "해장국", "고기집", "카페"])
    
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
                    st.warning(f"'{query}' 검색 결과가 없습니다. 지역을 넓히거나 다른 메뉴를 선택해 보세요.")
            else:
                st.error("API 통신 에러가 발생했습니다.")
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")
else:
    st.markdown("<h1>🍽️ 전국 맛집 3단계 정밀 탐색기</h1>", unsafe_allow_html=True)
    st.info("👈 좌측 메뉴에서 **'시·도 ➔ 시·군·구 ➔ 읍·면·동'**을 상세히 선택한 후 '탐색 시작' 버튼을 눌러주세요.")
