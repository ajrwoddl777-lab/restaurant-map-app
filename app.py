import streamlit as st
import requests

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
# 3. 전국 3단계 행정구역 실시간 로드 (캐싱 적용)
# ==========================================
@st.cache_data(ttl=604800)  # 1주일(604800초) 동안 데이터 캐싱
def load_korea_districts():
    hierarchy = {}
    try:
        # 대한민국 법정동 코드 오픈 API 실시간 호출
        url = "https://grpc-proxy-server-mkvo6j4wsq-du.a.run.app/v1/regcodes?regcode_pattern=*&is_ignore_zero=true"
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            for item in data.get('regcodes', []):
                name = item.get('name', '')
                parts = name.split()
                if not parts: continue
                
                sido = parts[0]
                sigungu, dong = None, None
                
                # 3단계 파싱 로직 (대도시 일반구 완벽 분리)
                if len(parts) == 2:
                    sigungu = parts[1]
                elif len(parts) >= 3:
                    # '성남시 분당구', '수원시 팔달구' 등 묶음 처리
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
        pass # API 호출 실패 시 아래 폴백 데이터로 자연스럽게 넘어감
        
    # 외부 통신 실패 시 작동하는 폴백(Fallback) 안전망 데이터
    return {
        "서울특별시": {
            "강남구": ["개포동", "논현동", "대치동", "도곡동", "삼성동", "세곡동", "수서동", "신사동", "압구정동", "역삼동", "일원동", "자곡동", "청담동"],
            "서초구": ["반포동", "방배동", "서초동", "양재동", "잠원동"]
        },
        "경기도": {
            "수원시 팔달구": ["교동", "남수동", "매교동", "매산로1가", "매산로2가", "매산로3가", "우만동", "인계동", "지동", "행궁동", "화서동"],
            "성남시 분당구": ["구미동", "금곡동", "백현동", "삼평동", "서현동", "수내동", "야탑동", "이매동", "정자동", "판교동"]
        },
        "경상남도": {
            "창원시 성산구": ["가음정동", "반송동", "사파동", "상남동", "성주동", "용지동", "웅남동", "중앙동"]
        }
    }

regions_data = load_korea_districts()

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
    dong_options = ["전체"] + dong_list  # '전체' 옵션을 최상단에 추가
    selected_dong = st.selectbox("🏘️ 3단계: 읍/면/동", dong_options)
    
    # 4단계: 카테고리 필터
    category = st.selectbox("🍽️ 메뉴 선택", ["통합 (맛집 전체)", "순대국", "스파게티", "돈가스", "뷔페", "해장국", "고기집", "카페"])
    
    st.write("---")
    search_clicked = st.button("탐색 시작 🚀", use_container_width=True, type="primary")

# ==========================================
# 5. 우측 메인 대시보드 (출력부)
# ==========================================
if search_clicked:
    # 검색 타이틀 렌더링
    location_title = f"{selected_sido} {selected_sigungu} {selected_dong if selected_dong != '전체' else ''}".strip()
    display_category = category.replace('통합 (맛집 전체)', '통합 맛집')
    st.markdown(f"<h2>🍽️ {location_title} <span style='color:#d32f2f;'>{display_category}</span> 탐색 결과</h2>", unsafe_allow_html=True)
    
    # 검색어(Query) 정밀 조합 로직
    search_keyword = category if category != "통합 (맛집 전체)" else "맛집"
    
    if selected_dong == "전체":
        query = f"{selected_sido} {selected_sigungu} {search_keyword}"
    else:
        query = f"{selected_sido} {selected_sigungu} {selected_dong} {search_keyword}"
        
    query = query.strip()
    
    # 카카오 로컬 API 통신
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    headers = {"Authorization": f"KakaoAK {KAKAO_API_KEY}"}
    
    # 학원/병원 등 오탐지 원천 차단 (음식점 FD6 / 카페 CE7 강제 지정)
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
