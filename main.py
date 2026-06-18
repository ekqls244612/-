import pandas as pd
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.chart import BarChart, Reference
import matplotlib.font_manager as fm


for f in fm.fontManager.ttflist:
    if "Malgun" in f.name or "맑은" in f.name:
        plt.rcParams["font.family"] = f.name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv("data/전처리완료.CSV", encoding="cp949")

result = df.groupby(["부서", "설비", "날짜", "요일"], as_index=False)["정지분"].sum()
result = result.rename(columns={"정지분": "비가동시간"})

result.to_excel("output/비가동시간.xlsx", index=False)

rate = df.groupby(["설비", "요일"], as_index=False)["정지분"].sum()
rate["비가동률"] = (rate["정지분"] / 1440 * 100).round(1)
pivot = rate.pivot(index="설비", columns="요일", values="비가동률")
pivot = pivot.reindex(columns=["월", "화", "수", "목", "금", "토"]).fillna(0).reset_index()

wb = load_workbook("output/비가동시간.xlsx")
ws = wb.create_sheet("시각화")
for row in [pivot.columns.tolist()] + pivot.values.tolist():
    ws.append(row)

last_row = pivot.shape[0] + 1
color_range = f"B2:G{last_row}"  # 요일 6개 열(비가동률 값) 범위
rule = ColorScaleRule(start_type="min", start_color="63BE7B",   # 낮음: 초록
                       mid_type="percentile", mid_value=50, mid_color="FFEB84",  # 중간: 노랑
                       end_type="max", end_color="F8696B")       # 높음: 빨강
ws.conditional_formatting.add(color_range, rule)

wb.save("output/비가동시간.xlsx")

team1 = df[df["부서"] == "생산1팀"]
eq_sum = team1.groupby("설비")["정지분"].sum().sort_values(ascending=False)

top10 = eq_sum.head(10)
others = eq_sum.iloc[10:].sum()
if others > 0:
    top10["기타"] = others

dept_sum = df.groupby("부서")["정지분"].sum().sort_values(ascending=False)
plt.figure(figsize=(8, 8))
plt.pie(dept_sum, labels=dept_sum.index, autopct="%.1f%%", startangle=90)
plt.title("부서별 비가동시간 비중", fontsize=14)
plt.tight_layout()
plt.show()

labels = [name if i < 10 else "" for i, name in enumerate(top10.index)]
plt.figure(figsize=(9, 9))
plt.pie(top10, labels=labels, autopct=lambda p: f"{p:.1f}%" if p > 0 else "", startangle=90)
plt.title("생산1팀 설비별 비가동시간 비중", fontsize=14)
plt.tight_layout()
plt.show()

import matplotlib.pyplot as plt

cause_order = df.groupby("대분류")["정지분"].sum().sort_values(ascending=False).index.tolist()

bars = []
for cat in cause_order:
    cat_df = df[df["대분류"] == cat].groupby("중분류")["정지분"].sum().sort_values(ascending=False)
    top5 = cat_df.head(5)
    other = cat_df.iloc[5:].sum()
    if other > 0:
        top5["기타"] = other
    bars.append((cat, top5))

fig, ax = plt.subplots(figsize=(12, 7))
for cat, vals in bars:
    vals_sorted = vals.sort_values(ascending=True)  # 작은 게 아래, 큰 게 위로 쌓임
    bottom = 0
    for name, v in vals_sorted.items():
        ax.bar(cat, v, bottom=bottom)
        if v / vals.sum() > 0.03:  # 너무 작은 조각은 글자 생략
            ax.text(cat, bottom + v / 2, name, ha="center", va="center", fontsize=9)
        bottom += v

ax.set_ylabel("비가동시간(분)")
plt.title("대분류별 비가동 (중분류 상위5+기타)", fontsize=14)
plt.tight_layout()
plt.show()