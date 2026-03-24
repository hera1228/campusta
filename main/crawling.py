import json
import requests
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from django.http import JsonResponse
from selenium import webdriver
from selenium.webdriver.common.by import By
import time
import re

import pandas as pd

from main.models import Timetable


def test(request):
    return JsonResponse({'data':1})

def crawler_k(request):
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    driver = webdriver.Chrome(options=options)

    url = "https://pts.map.naver.com/end-subway/bridges/timetable/web/1829"
    driver.get(url)
    time.sleep(2)

    # 요일 탭 목록
    day_tabs = ["평일", "토요일", "공휴일"]
    time_pattern = re.compile(r"\d{2}:\d{2}")
    all_results = {}
    day_int = 0 # 0:평일, 1: 토요일, 2: 공휴일

    for day in day_tabs:
        try:
            # 탭 클릭
            driver.find_element(By.XPATH, "//button[text()='평일']").click()
            time.sleep(1.2)

            rows = driver.find_elements(By.CSS_SELECTOR, "table.table_schedule tbody tr")
            sangbong = []
            chuncheon = []

            for row in rows:
                cols = row.find_elements(By.TAG_NAME, "td")
                if len(cols) == 2:
                    left = cols[0].text.strip()
                    right = cols[1].text.strip()

                    match_l = time_pattern.search(left)
                    match_r = time_pattern.search(right)

                    if match_l:
                        sangbong.append(match_l.group())
                    if match_r:
                        chuncheon.append(match_r.group())

            # 결과 저장
            all_results[day] = {
                "상봉행": sangbong,
                "춘천행": chuncheon
            }

            # 저장
            # 상봉행 저장 0
            for times in all_results[day]["상봉행"]:
                Timetable.objects.create(
                    transit_time=times,
                    dep_arr_flag=0,
                    day=day_int,
                    transit_type=0
                )
            # 춘천행 저장 1
            for times in all_results[day]["춘천행"]:
                Timetable.objects.create(
                    transit_time=times,
                    dep_arr_flag=1,
                    day=day_int,
                    transit_type=0
                )
            day_int+=1
        except Exception as e:
            print('error')
    driver.quit()

    return JsonResponse({'data': 1})

def crawler_itx(request):

    # 파일 열기
    file_path = "202503101957e3f8817700.xlsx"
    excel_file = pd.ExcelFile(file_path)

    # 시트 이름 확인
    sheet_names = excel_file.sheet_names

    # 결과 저장 딕셔너리
    namchuncheon_times = {}

    # 시트 반복
    for sheet in sheet_names:
        df = excel_file.parse(sheet)

        # '시발역' 열이 있는 경우 찾기
        if '시발역' not in df.columns:
            continue

        # '남춘천'에서 출발하는 행 필터
        target_row = df[df['시발역'] == '남춘천']

        if not target_row.empty:
            # 시간 데이터 추출
            time_values = []
            for value in target_row.iloc[0]:
                if isinstance(value, str) and ':' in value:
                    time_values.append(value[:5])  # 예: '06:10:00' → '06:10'
            namchuncheon_times[sheet] = time_values

    # 결과 출력
    print(namchuncheon_times)
    # url = "https://korailinfo.com/bbs/board.php?bo_table=gyeongchun&wr_id=23"  # 예시 페이지
    # res = requests.get(url)
    # res.encoding = 'utf-8'
    # soup = BeautifulSoup(res.text, 'html.parser')
    #
    # all_results = {
    #     '평일': [],
    #     '휴일': []
    # }
    #
    # # 대상 제목 목록
    # titles = soup.find_all(['h4', 'h5'])
    #
    # for title in titles:
    #     text = title.get_text(strip=True)
    #
    #     # 제목 아래 table 탐색
    #     table = title.find_next('table', id='table-fix3')
    #     if not table:
    #         continue
    #
    #     # 시간표 추출
    #     rows = table.select('tr.colored')
    #     times = []
    #
    #     for row in rows:
    #         tds = row.find_all('td')
    #         if tds:
    #             dep_time = tds[0].get_text(strip=True)
    #             if dep_time:
    #                 times.append(dep_time.zfill(5))  # 6:03 → 06:03
    #
    #     # 제목 키워드 분석 → all_results에 분류
    #     if '평일' in text:
    #         all_results['평일'].extend(times)
    #     elif '휴일' in text:
    #         all_results['공휴일'].extend(times)
    #
    #     print("📅 평일:", all_results['평일'])
    #     print("🎌 공휴일:", all_results['공휴일'])

    return JsonResponse({'data': 1})

def timeTable(request):
    data = json.loads(request.body.decode('utf-8'))
    if request.method == "GET":

        dep_arr_flag = data.get('dep_arr_flag') # 예: 0 (상봉행), 1 (춘천행)
        day = data.get('day') # 예: 0 (평일), 1 (토요일), 2 (공휴일)
        transit_type = data.get('transit_type') # 예: 0 (경춘선 등)

        now = datetime.now()
        threshold_time = (now + timedelta(minutes=15)).time()  # 현재 시각 + 15분

        queryset = Timetable.objects.filter(
            dep_arr_flag=dep_arr_flag,
            day=day,
            transit_type=transit_type,
            transit_time__gte=threshold_time  # 현재 기준 15분 이후만 필터링
        ).order_by('transit_time')

        # transit_time만 리스트로 추출
        time_list = [
            {
                "timetable_id": t.timetable_id,
                "transit_time": str(t.transit_time)[:5]
            }
            for t in queryset
        ]

    return JsonResponse({'time_list': time_list})