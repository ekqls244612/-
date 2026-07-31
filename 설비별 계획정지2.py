import pandas as pd

r = pd.read_csv("data/비가동세부현황_생산1팀_20260618_20260713.CSV", encoding="cp949", dtype=str, header=0)
r = r.iloc[:, :12]
r.columns = ["설비", "로트", "품목코드", "시작원본", "종료원본", "구분", "가동분", "정지분", "생산량", "대분류", "중분류", "소분류"]
r["설비"] = r["설비"].replace("", pd.NA).ffill()

day = r["시작원본"].str.extract(r'(\d+)일')[0].astype(int)
월 = day.apply(lambda d: "06" if d >= 18 else "07")
r["작업일자"] = pd.to_datetime("2026-" + 월 + "-" + day.astype(str).str.zfill(2))

r["가동분"] = pd.to_numeric(r["가동분"], errors="coerce")
r["정지분"] = pd.to_numeric(r["정지분"], errors="coerce")

tf06 = r[r["설비"] == "TF06"]
print("TF06 raw 행 수:", len(tf06))
print("TF06 작업일자 unique (정렬):", sorted(tf06["작업일자"].dt.strftime("%m-%d").unique()))

daily = tf06.groupby("작업일자").agg(가동합=("가동분","sum"), 정지합=("정지분","sum"), 행수=("구분","count"))
print(daily.loc["2026-07-01":"2026-07-05"])