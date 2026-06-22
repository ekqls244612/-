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

df = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig")
df = df[df["구분"] == "정지"]

result = df.groupby(["부서", "설비", "작업일자", "요일"], as_index=False)["정지분"].sum()
result = result.rename(columns={"정지분": "비가동시간"})
result["작업일자"] = pd.to_datetime(result["작업일자"]).dt.strftime("%m-%d")

result.to_excel("output/비가동시간.xlsx", index=False)

rate = df.groupby(["설비", "요일"], as_index=False)["정지분"].sum()
rate["비가동률"] = (rate["정지분"] / 1440 * 100).round(1)
pivot = rate.pivot(index="설비", columns="요일", values="비가동률")
pivot = pivot.reindex(columns=["월", "화", "수", "목", "금"]).fillna(0).reset_index()

wb = load_workbook("output/비가동시간.xlsx")

daily = result.groupby(["작업일자", "요일"], as_index=False)["비가동시간"].sum()
daily["라벨"] = daily.apply(lambda r: f"{int(r['작업일자'].split('-')[0])}/{int(r['작업일자'].split('-')[1])}({r['요일']})", axis=1)

# 날짜별 비가동시간
plt.figure(figsize=(16, 4))
plt.plot(daily["라벨"], daily["비가동시간"], marker="o")
plt.xlim(-0.5, len(daily) - 0.5)
plt.title("날짜별 비가동시간", fontsize=20, fontweight="bold")
plt.xlabel("날짜", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(rotation=45, fontsize=13)
plt.yticks(fontsize=13)
plt.ylim(30000, 80000)

target = daily[daily["작업일자"].isin(["04-24", "04-30"])]
if not target.empty:
    for _, row in target.iterrows():
        x_pos = daily.index[daily["작업일자"] == row["작업일자"]].tolist()[0]
        plt.annotate(row["라벨"],
                     xy=(x_pos, row["비가동시간"]),
                     xytext=(x_pos + 1.5, row["비가동시간"]),
                     fontsize=11,
                     ha="left",
                     va="center",
                     bbox=dict(boxstyle="square,pad=0.5", fc="white", ec="gray"),
                     arrowprops=dict(arrowstyle="-", color="gray"))

plt.tight_layout()
plt.show()

def get_figsize(n):
    return (max(6, n * 2), 4)

# 요일별 비가동시간
weekday_df = df.groupby("요일", as_index=False)["정지분"].sum().rename(columns={"정지분": "비가동시간"})
order = ["월", "화", "수", "목", "금"]
weekday_df["요일"] = pd.Categorical(weekday_df["요일"], categories=order, ordered=True)
weekday_df = weekday_df.sort_values("요일")

plt.figure(figsize=get_figsize(len(weekday_df)))
plt.plot(weekday_df["요일"], weekday_df["비가동시간"], marker="o")
plt.title("요일별 비가동시간", fontsize=20, fontweight="bold")
plt.xlabel("요일", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(fontsize=13)
plt.yticks(fontsize=13)
plt.ylim(400000, 600000)
plt.xlim(-0.5, len(weekday_df) - 0.5)
plt.tight_layout()
plt.show()

# 요일별 평균 비가동시간 (일자별 합계를 요일별 평균)
daily_total = df.groupby(["작업일자", "요일"], as_index=False)["정지분"].sum()
weekday_avg = daily_total.groupby("요일", as_index=False)["정지분"].mean().rename(columns={"정지분": "평균비가동시간"})
weekday_avg["요일"] = pd.Categorical(weekday_avg["요일"], categories=order, ordered=True)
weekday_avg = weekday_avg.sort_values("요일")

plt.figure(figsize=get_figsize(len(weekday_avg)))
plt.plot(weekday_avg["요일"], weekday_avg["평균비가동시간"], marker="o")
plt.title("요일별 평균 비가동시간", fontsize=20, fontweight="bold")
plt.xlabel("요일", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(fontsize=13)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(weekday_avg) - 0.5)
plt.ylim(48000, 57500)
plt.tight_layout()
plt.show()

month_df = result.copy()
month_df["월_num"] = month_df["작업일자"].str.split("-").str[0].astype(int)
month_df = month_df.groupby("월_num", as_index=False)["비가동시간"].sum()
month_df["월"] = month_df["월_num"].apply(lambda m: f"{m}월")
month_df = month_df.sort_values("월_num")

# 월별 비가동시간
plt.figure(figsize=get_figsize(len(month_df)))
plt.plot(month_df["월"], month_df["비가동시간"], marker="o")
plt.title("월별 비가동시간", fontsize=20, fontweight="bold")
plt.xlabel("월", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(fontsize=13)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(month_df) - 0.5)
plt.ylim(300000, 1500000)
plt.tight_layout()
plt.show()

daily_plan = df.groupby(["작업일자", "중분류"], as_index=False)["정지분"].sum()
daily_plan["작업일자"] = pd.to_datetime(daily_plan["작업일자"])
daily_plan["구분2"] = daily_plan["중분류"].apply(lambda x: "계획정지" if x == "계획정지" else "비계획정지")
daily_plan = daily_plan.groupby(["작업일자", "구분2"], as_index=False)["정지분"].sum()
daily_plan = daily_plan.sort_values("작업일자")

요일map = {0:"월",1:"화",2:"수",3:"목",4:"금",5:"토",6:"일"}
daily_plan["라벨"] = daily_plan["작업일자"].apply(lambda d: f"{d.month}/{d.day}({요일map[d.weekday()]})")

plt.figure(figsize=(16, 4))
for label, color in [("계획정지", "tab:blue"), ("비계획정지", "tab:orange")]:
    subset = daily_plan[daily_plan["구분2"] == label]
    plt.plot(subset["라벨"], subset["정지분"], marker="o", label=label, color=color)

plt.title("일자별 계획정지 vs 비계획정지 비가동시간 추이", fontsize=20, fontweight="bold")
plt.xlabel("날짜", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(rotation=45, fontsize=11)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(daily_plan["라벨"].unique()) - 0.5)
plt.legend(fontsize=11)
plt.tight_layout()
plt.show()