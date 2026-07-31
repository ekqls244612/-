import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

for f in fm.fontManager.ttflist:
    if "Malgun" in f.name or "맑은" in f.name:
        plt.rcParams["font.family"] = f.name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig")
df = df[df["구분"] == "정지"]

df_all = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig")

for team in ["생산1팀", "생산2팀"]:
    t = df_all[df_all["부서"] == team]
    가동 = t["가동분"].sum()
    정지 = t["정지분"].sum()
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.pie([가동, 정지], labels=["가동시간", "비가동시간"],
           colors=["tab:blue", "tab:orange"],
           autopct="%.1f%%", pctdistance=0.7,
           textprops={"fontsize": 13, "color": "black"})
    ax.set_title(f"{team}", fontsize=20, fontweight="bold")
    plt.tight_layout()
    plt.show()

dept = df.groupby("부서", as_index=False)["정지분"].sum().rename(columns={"정지분": "비가동시간"})

plt.figure(figsize=(5, 5))
plt.pie(dept["비가동시간"], labels=dept["부서"], autopct="%.1f%%", textprops={"fontsize": 13})
plt.title("부서별 비가동시간 비중", fontsize=20, fontweight="bold")
plt.tight_layout()
plt.show()

team1 = df[df["부서"] == "생산1팀"]
daily = team1.groupby(["작업일자", "요일"], as_index=False)["정지분"].sum().rename(columns={"정지분": "비가동시간"})
daily["작업일자"] = pd.to_datetime(daily["작업일자"]).dt.strftime("%m-%d")
daily["라벨"] = daily.apply(lambda r: f"{int(r['작업일자'].split('-')[0])}/{int(r['작업일자'].split('-')[1])}({r['요일']})", axis=1)
daily = daily.sort_values("작업일자")

plt.figure(figsize=(16, 4))
plt.plot(daily["라벨"], daily["비가동시간"], marker="o")
plt.title("생산1팀 날짜별 비가동시간", fontsize=20, fontweight="bold")
plt.xlabel("작업일자", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(rotation=45, fontsize=13)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(daily) - 0.5)
plt.ylim(20000, 40000)
highlight_dates = ["04-15", "04-24", "04-30", "05-15", "06-17"]
for d in highlight_dates:
    target = daily[daily["작업일자"] == d]
    if not target.empty:
        x_pos = target.index[0]
        y_val = target["비가동시간"].values[0]
        label = target["라벨"].values[0]
        if d == "06-17":
            x_text, align = x_pos - 1.5, "right"
        else:
            x_text, align = x_pos + 1.5, "left"
        plt.annotate(label,
                     xy=(x_pos, y_val),
                     xytext=(x_text, y_val),
                     fontsize=11,
                     ha=align,
                     va="center",
                     bbox=dict(boxstyle="square,pad=0.5", fc="white", ec="gray"),
                     arrowprops=dict(arrowstyle="-", color="gray"))
plt.tight_layout()
plt.show()

team2 = df[df["부서"] == "생산2팀"]
daily2 = team2.groupby(["작업일자", "요일"], as_index=False)["정지분"].sum().rename(columns={"정지분": "비가동시간"})
daily2["작업일자"] = pd.to_datetime(daily2["작업일자"]).dt.strftime("%m-%d")
daily2["라벨"] = daily2.apply(lambda r: f"{int(r['작업일자'].split('-')[0])}/{int(r['작업일자'].split('-')[1])}({r['요일']})", axis=1)
daily2 = daily2.sort_values("작업일자")

plt.figure(figsize=(16, 4))
plt.plot(daily2["라벨"], daily2["비가동시간"], marker="o", color="tab:blue")
plt.title("생산2팀 날짜별 비가동시간", fontsize=20, fontweight="bold")
plt.xlabel("작업일자", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(rotation=45, fontsize=13)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(daily2) - 0.5)
plt.ylim(20000, 40000)
highlight_dates = ["04-24", "04-30", "05-08", "06-12"]
for d in highlight_dates:
    target = daily2[daily2["작업일자"] == d]
    if not target.empty:
        x_pos = target.index[0]
        y_val = target["비가동시간"].values[0]
        label = target["라벨"].values[0]
        if d == "06-12":
            x_text, align = x_pos - 1.5, "right"
        else:
            x_text, align = x_pos + 1.5, "left"
        plt.annotate(label,
                     xy=(x_pos, y_val),
                     xytext=(x_text, y_val),
                     fontsize=11,
                     ha=align,
                     va="center",
                     bbox=dict(boxstyle="square,pad=0.5", fc="white", ec="gray"),
                     arrowprops=dict(arrowstyle="-", color="gray"))
plt.tight_layout()
plt.show()

from matplotlib import cm

# 전체 중분류 색 맵 정의 (상위 10개)
all_causes = df.groupby("중분류")["정지분"].sum().nlargest(10).index
color_map = {cause: cm.tab10(i) for i, cause in enumerate(all_causes)}

# 생산1팀 원인분석
team1_cause = df[df["부서"] == "생산1팀"]
top_causes_1 = team1_cause.groupby("중분류")["정지분"].sum().nlargest(10).index
team1_cause = team1_cause[team1_cause["중분류"].isin(top_causes_1)]
team1_pivot = team1_cause.groupby(["대분류", "중분류"], as_index=False)["정지분"].sum()
team1_pivot = team1_pivot.pivot_table(index="대분류", columns="중분류", values="정지분", aggfunc="sum", fill_value=0)

plt.figure(figsize=(10, 5))
colors_1 = [color_map.get(col, "gray") for col in team1_pivot.columns]
team1_pivot.plot(kind="bar", stacked=True, ax=plt.gca(), color=colors_1)
plt.title("생산1팀 비가동 원인 분석", fontsize=20, fontweight="bold")
plt.xlabel("대분류", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(rotation=0, fontsize=13)
plt.yticks(fontsize=13)
plt.legend(title="중분류", fontsize=11, title_fontsize=12)
plt.ylim(0, 1000000)
plt.tight_layout()
plt.savefig("output/생산1팀_원인 분석.png", dpi=150)
plt.show()

# 생산2팀 원인분석
team2_cause = df[df["부서"] == "생산2팀"]
top_causes_2 = team2_cause.groupby("중분류")["정지분"].sum().nlargest(10).index
team2_cause = team2_cause[team2_cause["중분류"].isin(top_causes_2)]
team2_pivot = team2_cause.groupby(["대분류", "중분류"], as_index=False)["정지분"].sum()
team2_pivot = team2_pivot.pivot_table(index="대분류", columns="중분류", values="정지분", aggfunc="sum", fill_value=0)

plt.figure(figsize=(10, 5))
colors_2 = [color_map.get(col, "gray") for col in team2_pivot.columns]
team2_pivot.plot(kind="bar", stacked=True, ax=plt.gca(), color=colors_2)
plt.title("생산2팀 비가동 원인 분석", fontsize=20, fontweight="bold")
plt.xlabel("대분류", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(rotation=0, fontsize=13)
plt.yticks(fontsize=13)
plt.legend(title="중분류", fontsize=11, title_fontsize=12)
plt.tight_layout()
plt.savefig("output/생산2팀_원인 분석.png", dpi=150)
plt.show()

plt.figure(figsize=(18, 4))
for team_name, color in [("생산1팀", "tab:blue"), ("생산2팀", "tab:green")]:
    t = df[(df["부서"] == team_name) & (df["중분류"] == "계획정지")]
    daily_plan = t.groupby(["작업일자", "요일"], as_index=False)["정지분"].sum()
    daily_plan["작업일자"] = pd.to_datetime(daily_plan["작업일자"]).dt.strftime("%m-%d")
    daily_plan["라벨"] = daily_plan.apply(lambda r: f"{int(r['작업일자'].split('-')[0])}/{int(r['작업일자'].split('-')[1])}({r['요일']})", axis=1)
    daily_plan = daily_plan.sort_values("작업일자").reset_index(drop=True)
    plt.plot(daily_plan["라벨"], daily_plan["정지분"], marker="o", color=color, label=team_name)

plt.title("계획정지 추이", fontsize=20, fontweight="bold")
plt.xlabel("날짜", fontsize=13)
plt.ylabel("비가동시간(분)", fontsize=13)
plt.xticks(daily_plan["라벨"], rotation=45, fontsize=11)
plt.yticks(fontsize=13)
plt.xlim(-0.5, len(daily_plan) - 0.5)
plt.legend(fontsize=11)
plt.tight_layout()
plt.show()