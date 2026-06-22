import pandas as pd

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

exclude_dates = ["2026-03-31", "2026-05-01", "2026-05-02", "2026-05-03", "2026-05-04", "2026-05-05", "2026-05-25", "2026-06-03"]
df = df[~df["작업일자"].isin(pd.to_datetime(exclude_dates)) & ~df["요일"].isin(["토", "일"])]
df = df.reset_index(drop=True)

pd.set_option("display.max_columns", None)
print(df.dtypes)
print(df.head())

df.to_csv("data/전처리완료2.csv", index=False, encoding="utf-8-sig")