import pandas as pd

df = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig")
df = df[df["구분"] == "정지"]

for 작업자, 그룹 in df.groupby("작업자"):
    총정지분 = 그룹["정지분"].sum()

    최다대분류 = 그룹.groupby("대분류")["정지분"].sum().idxmax()
    대분류분 = 그룹.groupby("대분류")["정지분"].sum().max()
    대분류율 = 대분류분 / 총정지분 * 100

    최다중분류 = 그룹.groupby("중분류")["정지분"].sum().idxmax()
    중분류분 = 그룹.groupby("중분류")["정지분"].sum().max()
    중분류율 = 중분류분 / 총정지분 * 100

    print(f"[{작업자}] 총 {총정지분:.0f}분")
    print(f"  대분류: {최다대분류} ({대분류분:.0f}분, {대분류율:.1f}%)")
    print(f"  중분류: {최다중분류} ({중분류분:.0f}분, {중분류율:.1f}%)")
    print()