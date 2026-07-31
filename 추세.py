import pandas as pd
import matplotlib.pyplot as plt
from openpyxl import load_workbook
import matplotlib.font_manager as fm
import numpy as np

for f in fm.fontManager.ttflist:
    if "Malgun" in f.name or "맑은" in f.name:
        plt.rcParams["font.family"] = f.name
        break
plt.rcParams["axes.unicode_minus"] = False

df_all = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig")
df = df_all[df_all["구분"] == "정지"].copy()

daily_denom = df_all.groupby("작업일자")[["가동분", "정지분"]].sum().sum(axis=1)

result = df.groupby(["부서", "설비", "작업일자", "요일"], as_index=False)["정지분"].sum()
result = result.rename(columns={"정지분": "비가동시간"})
result["작업일자"] = pd.to_datetime(result["작업일자"]).dt.strftime("%m-%d")
result.to_excel("output/비가동시간.xlsx", index=False)

wb = load_workbook("output/비가동시간.xlsx")

daily = df.groupby(["작업일자", "요일"], as_index=False)["정지분"].sum()
daily["분모"] = daily["작업일자"].map(daily_denom)
daily["비가동률"] = (daily["정지분"] / daily["분모"] * 100).round(2)
daily["작업일자"] = pd.to_datetime(daily["작업일자"]).dt.strftime("%m-%d")
daily["라벨"] = daily.apply(lambda r: f"{int(r['작업일자'].split('-')[0])}/{int(r['작업일자'].split('-')[1])}({r['요일']})", axis=1)

plt.figure(figsize=(18, 4.3))
plt.plot(daily["라벨"], daily["비가동률"], marker="o")
plt.xlim(-0.5, len(daily) - 0.5)
plt.ylim(45, 80)
plt.title("일자별 비가동률", fontsize=20, fontweight="bold")
plt.xlabel("일자", fontsize=13)
plt.ylabel("비가동률(%)", fontsize=13)
plt.xticks(rotation=45, fontsize=11)
plt.yticks(fontsize=13)

target = daily[daily["작업일자"].isin(["04-24", "04-30"])]
if not target.empty:
    for _, row in target.iterrows():
        x_pos = daily.index[daily["작업일자"] == row["작업일자"]].tolist()[0]
        plt.annotate(row["라벨"],
                     xy=(x_pos, row["비가동률"]),
                     xytext=(x_pos + 1.5, row["비가동률"]),
                     fontsize=11, ha="left", va="center",
                     bbox=dict(boxstyle="square,pad=0.5", fc="white", ec="gray"),
                     arrowprops=dict(arrowstyle="-", color="gray"))
plt.tight_layout()
plt.show()

def get_figsize(n):
    return (max(6, n * 1.5), 4)

weekday_denom = df_all.groupby("요일")[["가동분", "정지분"]].sum().sum(axis=1)
weekday_df = df.groupby("요일", as_index=False)["정지분"].sum()
weekday_df["비가동률"] = (weekday_df["정지분"] / weekday_df["요일"].map(weekday_denom) * 100).round(2)
order = ["월", "화", "수", "목", "금"]
weekday_df["요일"] = pd.Categorical(weekday_df["요일"], categories=order, ordered=True)
weekday_df = weekday_df.sort_values("요일")

plt.figure(figsize=get_figsize(len(weekday_df)))
plt.plot(weekday_df["요일"], weekday_df["비가동률"], marker="o")
plt.title("요일별 비가동률", fontsize=20, fontweight="bold")
plt.xlabel("요일", fontsize=13)
plt.ylabel("비가동률(%)", fontsize=13)
plt.xticks(fontsize=13)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(weekday_df) - 0.5)
plt.ylim(50, 60)
plt.tight_layout()
plt.show()

daily_total = df.groupby(["작업일자", "요일"], as_index=False)["정지분"].sum()
daily_total["분모"] = daily_total["작업일자"].map(daily_denom)
daily_total["비가동률"] = daily_total["정지분"] / daily_total["분모"] * 100
weekday_avg = daily_total.groupby("요일", as_index=False)["비가동률"].mean()
weekday_avg["요일"] = pd.Categorical(weekday_avg["요일"], categories=order, ordered=True)
weekday_avg = weekday_avg.sort_values("요일")

plt.figure(figsize=get_figsize(len(weekday_avg)))
plt.plot(weekday_avg["요일"], weekday_avg["비가동률"], marker="o")
plt.title("요일별 평균 비가동률", fontsize=20, fontweight="bold")
plt.xlabel("요일", fontsize=13)
plt.ylabel("비가동률(%)", fontsize=13)
plt.xticks(fontsize=13)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(weekday_avg) - 0.5)
plt.ylim(50, 60)
plt.tight_layout()
plt.show()

month_denom = df_all.copy()
month_denom["월_num"] = pd.to_datetime(month_denom["작업일자"]).dt.month
month_denom = month_denom.groupby("월_num")[["가동분", "정지분"]].sum().sum(axis=1)

month_df = df.copy()
month_df["월_num"] = pd.to_datetime(month_df["작업일자"]).dt.month
month_df = month_df.groupby("월_num", as_index=False)["정지분"].sum()
month_df["비가동률"] = (month_df["정지분"] / month_df["월_num"].map(month_denom) * 100).round(2)
month_df["월"] = month_df["월_num"].apply(lambda m: f"{m}월")
month_df = month_df.sort_values("월_num")

w, h = get_figsize(len(month_df))
plt.figure(figsize=(w+2.8, h))
plt.plot(month_df["월"], month_df["비가동률"], marker="o")
plt.title("월별 비가동률", fontsize=20, fontweight="bold")
plt.xlabel("월", fontsize=13)
plt.ylabel("비가동률(%)", fontsize=13)
plt.xticks(fontsize=13)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(month_df) - 0.5)
plt.ylim(50, 60)
plt.tight_layout()
plt.show()

금형재료교환_중분류 = ["규격교환", "금형대기", "금형수정", "부분교환", "제품조정", "재료교환", "재료대기", "재료반납", "재료이상"]
설비부품수리_중분류 = ["수리정지", "공압부위", "기계이상", "유압부위", "이송장치", "조정부위", "주모터", "보조모터", "전기이상", "제어부위"]

def classify_구분2(중분류):
    if 중분류 == "계획정지":
        return "계획정지"
    elif 중분류 in 금형재료교환_중분류:
        return "금형∙재료 교환"
    elif 중분류 in 설비부품수리_중분류:
        return "설비∙부품 수리"
    else:
        return "기타"

daily_plan = df.groupby(["작업일자", "중분류"], as_index=False)["정지분"].sum()
daily_plan["작업일자"] = pd.to_datetime(daily_plan["작업일자"])
daily_plan["분모"] = daily_plan["작업일자"].dt.strftime("%Y-%m-%d").map(daily_denom)
daily_plan["구분2"] = daily_plan["중분류"].apply(classify_구분2)
daily_plan = daily_plan.groupby(["작업일자", "구분2", "분모"], as_index=False)["정지분"].sum()
daily_plan["비가동률"] = (daily_plan["정지분"] / daily_plan["분모"] * 100).round(2)
daily_plan = daily_plan.sort_values("작업일자")

요일map = {0:"월",1:"화",2:"수",3:"목",4:"금",5:"토",6:"일"}
daily_plan["라벨"] = daily_plan["작업일자"].apply(lambda d: f"{d.month}/{d.day}({요일map[d.weekday()]})")

구분2_color = {"계획정지": "tab:blue", "금형∙재료 교환": "tab:orange", "설비∙부품 수리": "tab:green", "기타": "tab:red"}

plt.figure(figsize=(18, 4.3))
for label, color in 구분2_color.items():
    subset = daily_plan[daily_plan["구분2"] == label]
    plt.plot(subset["라벨"], subset["비가동률"], marker="o", label=label, color=color)

plt.xlabel("날짜", fontsize=13)
plt.ylabel("비가동률(%)", fontsize=13)
plt.xticks(rotation=45, fontsize=11)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(daily_plan["라벨"].unique()) - 0.5)
plt.ylim(0, 70)
plt.legend(fontsize=11)
plt.tight_layout()
plt.show()

df["시작시간"] = pd.to_datetime(df["시작"].astype(str), format="%H:%M:%S").dt.hour
hourly = df.groupby("시작시간", as_index=False)["정지분"].sum().rename(columns={"정지분": "비가동시간"})
hourly = hourly.sort_values("시작시간")
hourly["시간대"] = hourly["시작시간"].apply(lambda h: f"{h}시")

plt.figure(figsize=(18, 4))
plt.plot(hourly["시간대"], hourly["비가동시간"], marker="o")
plt.title("시간대별 총 비가동시간", fontsize=20, fontweight="bold")
plt.xlabel("시간대", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(fontsize=13)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(hourly) - 0.5)
plt.tight_layout()
plt.show()

for month_num, month_name in [(4, "4월"), (5, "5월"), (6, "6월")]:
    month_loop_df = df[pd.to_datetime(df["작업일자"]).dt.month == month_num].copy()
    month_loop_df["시작시간"] = pd.to_datetime(month_loop_df["시작"].astype(str), format="%H:%M:%S").dt.hour
    hourly_m = month_loop_df.groupby("시작시간", as_index=False)["정지분"].sum().rename(columns={"정지분": "비가동시간"})
    hourly_m = hourly_m.sort_values("시작시간")
    hourly_m["시간대"] = hourly_m["시작시간"].apply(lambda h: f"{h}시")

    plt.figure(figsize=(16, 4))
    plt.plot(hourly_m["시간대"], hourly_m["비가동시간"], marker="o")
    plt.title(f"{month_name} 시간대별 총 비가동시간", fontsize=20, fontweight="bold")
    plt.xlabel("시간대", fontsize=13)
    plt.ylabel("비가동시간(분)", fontsize=13)
    plt.xticks(fontsize=13)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(hourly_m) - 0.5)
    plt.tight_layout()
    plt.show()

print(f"\n일평균 비가동률: {daily_total['비가동률'].mean():.1f}%")

for 구분 in ["계획정지", "금형∙재료 교환", "설비∙부품 수리", "기타"]:
    avg = daily_plan[daily_plan["구분2"] == 구분]["비가동률"].mean()
    print(f"{구분} 일평균 비가동률: {avg:.1f}%")

for 날짜, 라벨 in [("04-24", "4/24"), ("04-30", "4/30")]:
    row = daily[daily["작업일자"] == 날짜]
    if not row.empty:
        print(f"{라벨} 비가동률: {row['비가동률'].values[0]:.1f}%")

print("\n[요일별 비가동률]")
for _, row in weekday_df.iterrows():
    print(f"  {row['요일']}: {row['비가동률']:.1f}%")
print(f"  요일 평균: {weekday_df['비가동률'].mean():.1f}%")

print("\n[월별 비가동률]")
for _, row in month_df.iterrows():
    print(f"  {row['월_num']}월: {row['비가동률']:.1f}%")
print(f"  월 평균: {month_df['비가동률'].mean():.1f}%")

print(f"\n[시간대별 평균 비가동시간]")
print(f"  전체 평균: {hourly['비가동시간'].mean():.0f}분")
총비가동 = hourly["비가동시간"].sum()
for h in [5, 8, 17, 20]:
    row = hourly[hourly["시작시간"] == h]
    if not row.empty:
        값 = row["비가동시간"].values[0]
        print(f"  {h}시: {값:.0f}분 ({값/총비가동*100:.1f}%)")