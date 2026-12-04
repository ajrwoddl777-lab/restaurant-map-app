import streamlit as st
import requests

# 1. 페이지 초기 설정
st.set_page_config(page_title="프리미엄 전국 맛집 검색기", page_icon="🍲", layout="wide", initial_sidebar_state="expanded")

# 2. 반응형 CSS Grid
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

# 3. API 키 로드
try:
    KAKAO_API_KEY = st.secrets["KAKAO_API_KEY"]
except KeyError:
    st.error("❗ Streamlit Secrets에 'KAKAO_API_KEY'가 설정되지 않았습니다.")
    st.stop()

# 4. 행정구역 데이터
regions = {
    "서울": ["강남구", "강동구", "강북구", "강서구", "관악구", "광진구", "구로구", "금천구", "노원구", "도봉구", "동대문구", "동작구", "마포구", "서대문구", "서초구", "성동구", "성북구", "송파구", "양천구", "영등포구", "용산구", "은평구", "종로구", "중구", "중랑구"],
    "부산": ["강서구", "금정구", "기장군", "남구", "동구", "동래구", "부산진구", "북구", "사상구", "사하구", "서구", "수영구", "연제구", "영도구", "중구", "해운대구"],
    "대구": ["남구", "달서구", "달성군", "동구", "북구", "서구", "수성구", "중구", "군위군"],
    "인천": ["강화군", "계양구", "미추홀구", "남동구", "동구", "부평구", "서구", "연수구", "옹진군", "중구"],
    "광주": ["광산구", "남구", "동구", "북구", "서구"],
    "대전": ["대덕구", "동구", "서구", "유성구", "중구"],
    "울산": ["남구", "동구", "북구", "울주군", "중구"],
    "세종": ["세종특별자치시"],
    "경기": ["수원시", "성남시", "의정부시", "안양시", "부천시", "광명시", "평택시", "동두천시", "안산시", "고양시", "과천시", "구리시", "남양주시", "오산시", "시흥시", "군포시", "의왕시", "하남시", "용인시", "파주시", "이천시", "안성시", "김포시", "화성시", "광주시", "양주시", "포천시", "여주시", "연천군", "가평군", "양평군"],
    "강원": ["춘천시", "원주시", "강릉시", "동해시", "태백시", "속초시", "삼척시", "홍천군", "횡성군", "영월군", "평창군", "정선군", "철원군", "화천군", "양구군", "인제군", "고성군", "양양군"],
    "충북": ["청주시", "충주시", "제천시", "보은군", "옥천군", "영동군", "증평군", "진천군", "괴산군", "음성군", "단양군"],
    "충남": ["천안시", "공주시", "보령시", "아산시", "서산시", "논산시", "계룡시", "당진시", "금산군", "부여군", "서천군", "청양군", "홍성군", "예산군", "태안군"],
    "전북": ["전주시", "군산시", "익산시", "정읍시", "남원시", "김제시", "완주군", "진안군", "무주군", "장수군", "임실군", "순창군", "고창군", "부안군"],
    "전남": ["목포시", "여수시", "순천시", "나주시", "광양시", "담양군", "곡성군", "구례군", "고흥군", "보성군", "화순군", "장흥군", "강진군", "해남군", "영암군", "무안군", "함평군", "영광군", "장성군", "완도군", "진도군", "신안군"],
    "경북": ["포항시", "경주시", "김천시", "안동시", "구미시", "영주시", "영천시", "상주시", "문경시", "경산시", "의성군", "청송군", "영양군", "영덕군", "청도군", "고령군", "성주군", "칠곡군", "예천군", "봉화군", "울진군", "울릉군"],
    "경남": ["창원시", "진주시", "통영시", "사천시", "김해시", "밀양시", "거제시", "양산시", "의령군", "함안군", "창녕군", "고성군", "남해군", "하동군", "산청군", "함양군", "거창군", "합천군"],
    "제주": ["제주시", "서귀포시"]
}

# 5. 좌측 사이드바 (제어부)
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: #d32f2f;'>🔍 로컬 맛집 탐색기</h2>", unsafe_allow_html=True)
    st.write("---")
    
    selected_region = st.selectbox("📍 시/도 선택", list(regions.keys()))
    selected_district = st.selectbox("📌 구/군 선택", regions[selected_region])
    category = st.selectbox("🍽️ 메뉴 선택", ["통합 Top15 (맛집 전체)", "순대국", "스파게티", "돈가스", "뷔페", "해장국", "고기집", "카페"])
    
    filter_type = st.selectbox("⭐ 맛집 검증 기준", [
        "기본 (메뉴 위주 정밀 검색)", 
        "🏆 블루리본 / 미쉐린 인증", 
        "🔥 웨이팅 / 줄서는 맛집", 
        "📺 방송 출연 (TV 맛집)", 
        "👨‍🌾 현지인 추천 / 노포"
    ])
    
    st.write("---")
    search_clicked = st.button("탐색 시작 🚀", use_container_width=True, type="primary")

# 6. 우측 메인 대시보드
if search_clicked:
    st.markdown(f"<h2>🍽️ {selected_region} {selected_district} <span style='color:#d32f2f;'>탐색 결과</span></h2>", unsafe_allow_html=True)
    
    if filter_type == "기본 (메뉴 위주 정밀 검색)":
        search_keyword = category if category != "통합 Top15 (맛집 전체)" else "맛집"
        query = f"{selected_region} {selected_district} {search_keyword}"
    else:
        st.warning(f"💡 **[프리미엄 필터 가동]** 검색 결과 보장을 위해 지정하신 '{category}' 대신 지역 내 **{filter_type.split(' ')[1]}** 식당 전체를 탐색합니다.")
        
        if filter_type == "🏆 블루리본 / 미쉐린 인증":
            query = f"{selected_region} {selected_district} 블루리본"
        elif filter_type == "🔥 웨이팅 / 줄서는 맛집":
            query = f"{selected_region} {selected_district} 핫플 맛집"
        elif filter_type == "📺 방송 출연 (TV 맛집)":
            query = f"{selected_region} {selected_district} 방송출연 맛집"
        elif filter_type == "👨‍🌾 현지인 추천 / 노포":
            query = f"{selected_region} {selected_district} 현지인 노포"
            
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    headers = {"Authorization": f"KakaoAK {KAKAO_API_KEY}"}
    
    # [핵심 보완] 카카오 API 검색 시 카테고리를 강제 지정 (카페 선택 시 CE7, 그 외 무조건 FD6(음식점)만 허용)
    cat_code = "CE7" if category == "카페" else "FD6"
    params = {
        "query": query, 
        "category_group_code": cat_code,  # 이 설정으로 학원, 병원 등이 100% 차단됩니다.
        "size": 15, 
        "sort": "accuracy"
    }
    
    with st.spinner("데이터를 선별 중입니다..."):
        try:
            response = requests.get(url, headers=headers, params=params)
            if response.status_code == 200:
                places = response.json().get('documents', [])
                
                if places:
                    st.success(f"조건을 만족하는 **{len(places)}개**의 실제 식당을 찾았습니다.")
                    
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
                    st.warning("해당 조건에 맞는 식당이 없습니다. 다른 지역이나 기준을 선택해 보세요.")
            else:
                st.error("API 통신 에러가 발생했습니다.")
        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")
else:
    st.markdown("<h1>🍽️ 전국 맛집 정밀 탐색기</h1>", unsafe_allow_html=True)
    st.info("👈 좌측 메뉴에서 지역과 검증 기준을 선택한 후 '탐색 시작' 버튼을 눌러주세요.")
