import pandas as pd
import numpy as np
np.set_printoptions(threshold=np.inf)

df = pd.read_excel("data/단조작업실적_20260401_20260617.xlsx", dtype=str)

df["작업일자"] = pd.to_datetime(df["작업일자"], format="%Y%m%d")
df.insert(df.columns.get_loc("작업일자") + 1, "요일", df["작업일자"].dt.day_name().map({"Monday":"월","Tuesday":"화","Wednesday":"수","Thursday":"목","Friday":"금","Saturday":"토","Sunday":"일"}))

시작시간 = df["시작"].str.extract(r'(\d{2}):\d{2}')[0].astype(int)
df.insert(df.columns.get_loc("요일") + 1, "주야간", 시작시간.apply(lambda h: "주간" if 8 <= h <= 19 else "야간"))

for col in ["설비", "로트", "품목코드", "구분", "대분류", "중분류", "소분류", "세부사항", "작업자", "부서"]:
    df[col] = df[col].astype(str).str.strip()

df["대분류"] = df["대분류"].replace(".", float("nan"))

for col in ["시작", "종료"]:
    df[col] = pd.to_datetime(df[col].str.extract(r'(\d{2}:\d{2})')[0], format="%H:%M").dt.time

for col in ["가동분", "정지분", "생산량"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").round(1)

df = df.drop(columns=["공정", "상태"], errors="ignore")

def load_추가(path, team, force_month=None):
    r = pd.read_csv(path, encoding="cp949", dtype=str, header=0)
    세부 = r.iloc[:, 12]
    r = r.iloc[:, :12]
    r.columns = ["설비", "로트", "품목코드", "시작원본", "종료원본", "구분", "가동분", "정지분", "생산량", "대분류", "중분류", "소분류"]
    r["설비"] = r["설비"].replace("", pd.NA).ffill()
    for col in ["로트", "품목코드"]:
        r[col] = r[col].replace("", pd.NA)
        r[col] = r.groupby("설비")[col].ffill()
    day = r["시작원본"].str.extract(r'(\d+)일')[0].astype(int)
    월 = day.apply(lambda d: "06" if d >= 18 else "07") if force_month is None else force_month
    r["작업일자"] = pd.to_datetime("2026-" + 월 + "-" + day.astype(str).str.zfill(2))
    r["시작"] = pd.to_datetime(r["시작원본"].str.extract(r'(\d{2}:\d{2})')[0], format="%H:%M").dt.time
    r["종료"] = pd.to_datetime(r["종료원본"].str.extract(r'(\d{2}:\d{2})')[0], format="%H:%M").dt.time
    r["요일"] = r["작업일자"].dt.day_name().map({"Monday":"월","Tuesday":"화","Wednesday":"수","Thursday":"목","Friday":"금","Saturday":"토","Sunday":"일"})
    r["주야간"] = r["시작"].apply(lambda t: "주간" if 8 <= t.hour <= 19 else "야간")
    r["부서"] = team
    r["세부사항"] = 세부.where(r["중분류"] == "계획정지").str.replace("?", " ", regex=False).str.strip()
    r["작업자"] = pd.NA
    for col in ["설비", "로트", "품목코드", "구분", "대분류", "중분류", "소분류"]:
        r[col] = r[col].astype(str).str.strip()
    r["대분류"] = r["대분류"].replace(".", float("nan"))
    for col in ["가동분", "정지분", "생산량"]:
        r[col] = pd.to_numeric(r[col], errors="coerce").round(1)
    return r[df.columns]

추가1 = load_추가("data/비가동세부현황_생산1팀_20260618_20260713.CSV", "생산1팀")
추가2 = load_추가("data/비가동세부현황_생산2팀_20260618_20260713.CSV", "생산2팀")
추가3 = load_추가("data/비가동세부현황_생산1팀_20260714_20260724.csv", "생산1팀", force_month="07")
추가4 = load_추가("data/비가동세부현황_생산2팀_20260714_20260724.csv", "생산2팀", force_month="07")
df = pd.concat([df, 추가1, 추가2, 추가3, 추가4], ignore_index=True)

exclude_dates = ["2026-03-31", "2026-05-01", "2026-05-02", "2026-05-03", "2026-05-04", "2026-05-05", "2026-05-25", "2026-06-03", "2026-07-17"]
df = df[~df["작업일자"].isin(pd.to_datetime(exclude_dates)) & ~df["요일"].isin(["토", "일"]) & ~df["설비"].isin(["TF16", "TF100"])]
df = df.reset_index(drop=True)

pd.set_option("display.max_columns", None)
print(df.dtypes)
print(df.head())

df["소분류"] = df["소분류"].replace("퇴근", "1시프트")

금형재료교환_중분류 = ["규격교환", "금형대기", "금형수정", "부분교환", "제품조정", "재료교환", "재료대기", "재료반납", "재료이상"]
설비부품수리_중분류 = ["수리정지", "공압부위", "기계이상", "유압부위", "이송장치", "조정부위", "주모터", "보조모터", "전기이상", "제어부위"]
df["대분류"] = df["중분류"].apply(lambda x: "계획정지" if x == "계획정지" else ("금형∙재료 교환" if x in 금형재료교환_중분류 else ("설비∙부품 수리" if x in 설비부품수리_중분류 else "기타")))

생관재분류대상 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("철통|용기", na=False)
df.loc[생관재분류대상, "대분류"] = "기타"
df.loc[생관재분류대상, "중분류"] = "용기대기"
df.loc[생관재분류대상, "소분류"] = pd.NA

생관재분류대상2 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("다이스대기|재료.입고대기|재료 없음|재료 꼬임|재료 확인 중|재료입고대기|재료 입고대기|재료대기|재료 재고|라이방|재료 대기|재고없음|입고중|원재료 대기", na=False)
df.loc[생관재분류대상2, "대분류"] = "금형∙재료 교환"
df.loc[생관재분류대상2, "중분류"] = "재료대기"
df.loc[생관재분류대상2, "소분류"] = pd.NA

생관재분류대상3 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("70호|70 작업|62 우선|17호|22호기|tf88|TF88|88호기|88마무리|9호기|74기|84호기|동시작업|99호|67우선|67호|68호|18호|26호|102호|107호|107우선|TF15호|TF 15호|14호|TF102|99개발품|72 가동준비|99호동시|67호|tf95호기|15호기|94우선|94마무리|94 마무리|tf102|72설비|99작업|18,|17호기|33 금형교환|33호|33 재료|33우선|TF18|TF20|20호|28호|62우선|62  부분|62호|72호|프레스지원|설비지원|74호기|7,89|89호기|10호기|09호기|TF-84|04호기|TF-64|6호기|6,7호기|02호기|TF100|72호기|TF72|TF70|69작업|70호기|61호기|61.|102지원|106마무리작업|96재료교환|96동시규격교환|TF09|TF-71|TF84|105호기|TF107|99호기|TF61|94규격|94호|TF61|tf33|90호기|94호기|94호|68호기|33호기|33 호기|69호기|69호|69우선작업|96|67호기|81호|24호기|14호기|65호기|62호기|90.|87호기|75호", na=False)
df.loc[생관재분류대상3, "소분류"] = "설비지원"

생관재분류대상4 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("기어유|오일|윤할류|윤활유|방청유", na=False)
df.loc[생관재분류대상4, "소분류"] = "오일교환"

생관재분류대상5 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("금형 교환|규격교환", na=False)
df.loc[생관재분류대상5, "대분류"] = "금형∙재료 교환"
df.loc[생관재분류대상5, "중분류"] = "규격교환"
df.loc[생관재분류대상5, "소분류"] = pd.NA

생관재분류대상6 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("재료교환|알맹이|알멩이", na=False)
df.loc[생관재분류대상6, "대분류"] = "금형∙재료 교환"
df.loc[생관재분류대상6, "중분류"] = "재료교환"
df.loc[생관재분류대상6, "소분류"] = pd.NA

생관재분류대상7 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("작업지시대기|정취|1시프트|생산지시 없음|1 시프트", na=False)
df.loc[생관재분류대상7, "소분류"] = "1시프트"

생관재분류대상8 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("펀치 TR 교환|부분교환|마모교환|와샤 교환", na=False)
df.loc[생관재분류대상8, "대분류"] = "금형∙재료 교환"
df.loc[생관재분류대상8, "중분류"] = "부분교환"
df.loc[생관재분류대상8, "소분류"] = "4# 펀치 교환"

생관재분류대상9 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("펀치 대기|다이스 대기|금형입고대기|금형 재고 파악중|금형미입고|다이스미입고|다이스 확인|금형입고확인|금형무|금형 입고 확인|금현 준비|금형외준비|금형셋트대기|재고 무|제고 무|다이스 무|다이스 재고|재고확인|입고 완료|재고무|다이스 입고대기|재고 확인|금형 불량으로 인한 수정|금형준비|금형 준비|금형 확인|금형 이상확인|펀치 입고대기|펀치 품질확인|교환대기", na=False)
df.loc[생관재분류대상9, "대분류"] = "금형∙재료 교환"
df.loc[생관재분류대상9, "중분류"] = "금형대기"
df.loc[생관재분류대상9, "소분류"] = "기타"

생관재분류대상10 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("작업종료|다음 작업 준비|퇴근 주변정리|청소|다음작업 준비|정리정돈|센서 청소|주변 정리|이동표|필터 청소|작업지시 대기|TPM|설비주위", na=False)
df.loc[생관재분류대상10, "대분류"] = "기타"
df.loc[생관재분류대상10, "중분류"] = "작업대기"
df.loc[생관재분류대상10, "소분류"] = pd.NA

생관재분류대상11 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("작업자 없음|교대자 없음|근무자 없음|인원대기", na=False)
df.loc[생관재분류대상11, "소분류"] = "인원결원"

생관재분류대상12 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("타 금형 수정|금형가공|금형수정대기", na=False)
df.loc[생관재분류대상12, "대분류"] = "금형∙재료 교환"
df.loc[생관재분류대상12, "중분류"] = "금형수정"
df.loc[생관재분류대상12, "소분류"] = "절단날"

생관재분류대상13 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("설비수리|설비이상|수리점검|수리정지|설비폐기|설비 폐기", na=False)
df.loc[생관재분류대상13, "대분류"] = "설비∙부품 수리"
df.loc[생관재분류대상13, "중분류"] = "수리정지"
df.loc[생관재분류대상13, "소분류"] = pd.NA

생관재분류대상14 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("제품조정|다이스 확인", na=False)
df.loc[생관재분류대상14, "대분류"] = "금형∙재료 교환"
df.loc[생관재분류대상14, "중분류"] = "제품조정"
df.loc[생관재분류대상13, "소분류"] = pd.NA

생관재분류대상15 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("재료이상", na=False)
df.loc[생관재분류대상15, "대분류"] = "금형∙재료 교환"
df.loc[생관재분류대상15, "중분류"] = "재료이상"
df.loc[생관재분류대상15, "소분류"] = pd.NA

가동중정상가동대상16 = df["세부사항"].str.contains("계획연차", na=False)
df.loc[가동중정상가동대상16, "소분류"] = "계획년차"

생관재분류대상17 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("제품검사후|제품 검사후", na=False)
df.loc[생관재분류대상17, "대분류"] = "기타"
df.loc[생관재분류대상17, "중분류"] = "검사대기"
df.loc[생관재분류대상17, "소분류"] = pd.NA

생관재분류대상18 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("전기점검", na=False)
df.loc[생관재분류대상18, "대분류"] = "설비∙부품 수리"
df.loc[생관재분류대상18, "중분류"] = "전기이상"
df.loc[생관재분류대상18, "소분류"] = pd.NA

생관재분류대상19 = (df["소분류"] == "생관요청") & df["세부사항"].str.contains("개발품", na=False)
df.loc[생관재분류대상19, "대분류"] = "기타"
df.loc[생관재분류대상19, "중분류"] = "개발품"
df.loc[생관재분류대상19, "소분류"] = pd.NA

입고대기대상 = df["세부사항"].str.contains("입고 대기|재료재고", na=False)
df.loc[입고대기대상, "대분류"] = "금형∙재료 교환"
df.loc[입고대기대상, "중분류"] = "재료대기"
df.loc[입고대기대상, "소분류"] = pd.NA

POP대상 = df["세부사항"].str.contains("pop수신이상|가동중|ERP 접속 지연|pop 오류|erp 끊어짐|erp 이상|ERP 오류|통신오류|POP 접속|POP 수신|POP이상|POP 이상|POP순간|POP가동미사용|POP통신|POP수신|POP정지|POP 수량|POP오류|pop 작동|기계 가동 중|pop이상|pop순간정지|pop통신", na=False)
df.loc[POP대상, "가동분"] = df.loc[POP대상, "가동분"] + df.loc[POP대상, "정지분"]
df.loc[POP대상, "정지분"] = 0
df.loc[POP대상, "구분"] = "가동"
df.loc[POP대상, "대분류"] = "기타"
df.loc[POP대상, "중분류"] = pd.NA
df.loc[POP대상, "소분류"] = pd.NA

df.loc[df["세부사항"].str.contains("생산계획", na=False), "소분류"] = "1시프트"

df.to_csv("data/전처리완료2.csv", index=False, encoding="utf-8-sig")

print("\n[정지 & 세부사항 POP 포함] 세부사항 유니크값")
print(df[(df["구분"]=="정지")&df["세부사항"].str.contains("POP",na=False)]["세부사항"].unique())

print("\n[소분류=생관요청] 세부사항 유니크값")
print(df[df["소분류"]=="생관요청"]["세부사항"].unique())

import os
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

전체정지 = df[df["구분"] == "정지"]["정지분"].sum()
정지 = df[df["구분"] == "정지"]

소분류_비중 = (정지[정지["중분류"] == "계획정지"].groupby("소분류")["정지분"].sum() / 전체정지 * 100).sort_values(ascending=False)
중분류_비중 = 정지.groupby("중분류")["정지분"].sum() / 전체정지 * 100
기타_중분류 = sorted(정지[정지["대분류"] == "기타"]["중분류"].dropna().unique())

그룹목록 = [
    ("계획정지", 소분류_비중.index.tolist(), 소분류_비중, "계획정지 비율"),
    ("수리정지", ["수리정지"], 중분류_비중, "설비∙부품 수리 비율"),
    ("금형", ["규격교환", "금형대기", "금형수정", "부분교환", "제품조정"], 중분류_비중, "금형∙재료 교환 비율"),
    ("재료", ["재료교환", "재료대기", "재료반납", "재료이상"], 중분류_비중, "금형∙재료 교환 비율"),
    ("기계", ["공압부위", "기계이상", "유압부위", "이송장치", "조정부위"], 중분류_비중, "설비∙부품 수리 비율"),
    ("전기", ["주모터", "보조모터", "전기이상", "제어부위"], 중분류_비중, "설비∙부품 수리 비율"),
    ("기타", 기타_중분류, 중분류_비중, "기타 비율"),
]

비율컬럼 = ["계획정지 비율", "금형∙재료 교환 비율", "설비∙부품 수리 비율", "기타 비율"]

wb = Workbook()
ws = wb.active
ws.title = "대중소분류 비중"
ws.append(["대분류", "세부구분"] + 비율컬럼)
for c in ws[1]:
    c.font = Font(bold=True)
    c.alignment = Alignment(horizontal="center", vertical="center")

row = 2
합계 = {c: 0.0 for c in 비율컬럼}

for 대, 항목들, 비중, 컬럼 in 그룹목록:
    시작행 = row
    그룹합 = 비중.reindex(항목들).fillna(0).sum()
    for i, 항목 in enumerate(항목들):
        값 = round(비중.get(항목, 0), 2)
        대라벨 = f"{대}({그룹합:.1f}%)" if i == 0 else ""
        표시항목 = "" if 대 == "수리정지" else 항목
        ws.append([대라벨, 표시항목, *[값 if c == 컬럼 else "" for c in 비율컬럼]])
        합계[컬럼] += 값
        row += 1
    if row - 1 > 시작행:
        ws.merge_cells(start_row=시작행, end_row=row - 1, start_column=1, end_column=1)
    ws.cell(row=시작행, column=1).alignment = Alignment(horizontal="center", vertical="center")

ws.append(["합계", ""] + [round(합계[c], 1) for c in 비율컬럼])
for c in ws[row]:
    c.font = Font(bold=True)

for r in range(2, row + 1):
    for col in range(3, 7):
        ws.cell(row=r, column=col).number_format = "0.0#"

ws.column_dimensions["A"].width = 22
ws.column_dimensions["B"].width = 14
for col in "CDEF":
    ws.column_dimensions[col].width = 15

os.makedirs("output", exist_ok=True)
wb.save("output/대중소분류_비중.xlsx")