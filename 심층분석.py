import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import cm
import matplotlib.font_manager as fm

for f in fm.fontManager.ttflist:
    if "Malgun" in f.name or "맑은" in f.name:
        plt.rcParams["font.family"] = f.name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig")
df = df[df["구분"] == "정지"]

all_causes = df.groupby("중분류")["정지분"].sum().nlargest(10).index
color_map = {cause: cm.tab10(i) for i, cause in enumerate(all_causes)}

for date, label in [("2026-04-24", "4/24(금)"), ("2026-04-30", "4/30(목)")]:
    day_df = df[df["작업일자"] == date]

    detail = day_df.groupby(["대분류", "중분류", "소분류"], as_index=False)["정지분"].sum()
    detail = detail.rename(columns={"정지분": "비가동시간"}).sort_values("비가동시간", ascending=False)
    detail.to_csv(f"output/{label.replace('/', '')}_대분류중분류소분류.csv", index=False, encoding="utf-8-sig")

    cause_1 = day_df.copy()
    top_10 = cause_1.groupby("중분류")["정지분"].sum().nlargest(10).index
    cause_1 = cause_1[cause_1["중분류"].isin(top_10)]
    cause_1_pivot = cause_1.groupby(["대분류", "중분류"], as_index=False)["정지분"].sum().pivot_table(index="대분류", columns="중분류", values="정지분", aggfunc="sum", fill_value=0)

    plt.figure(figsize=(12, 6))
    colors_1 = [color_map.get(col, "gray") for col in cause_1_pivot.columns]
    cause_1_pivot.plot(kind="bar", stacked=True, ax=plt.gca(), color=colors_1)
    plt.title(f"{label} 비가동 원인 분석", fontsize=20, fontweight="bold")
    plt.xlabel("대분류", fontsize=13)
    plt.ylabel("비가동시간(분)", fontsize=13)
    plt.xticks(rotation=0, fontsize=13)
    plt.yticks(fontsize=13)
    plt.legend(title="중분류", fontsize=11, title_fontsize=12)
    plt.tight_layout()
    plt.savefig(f"output/{label.replace('/', '')}_대분류별.png", dpi=150)
    plt.show()

    cause_2 = day_df.groupby(["중분류", "소분류"], as_index=False)["정지분"].sum()
    cause_2_pivot = cause_2.pivot_table(index="중분류", columns="소분류", values="정지분", aggfunc="sum", fill_value=0)

    jehoek_cols = cause_2_pivot.loc[["계획정지"]].T.sort_values("계획정지", ascending=False).head(5).index.tolist() if "계획정지" in cause_2_pivot.index else []

    plt.figure(figsize=(14, 6))
    ax = cause_2_pivot.plot(kind="bar", stacked=True, ax=plt.gca(), legend=False)
    plt.title(f"{label} 비가동 원인 분석", fontsize=20, fontweight="bold")
    plt.xlabel("중분류", fontsize=13)
    plt.ylabel("비가동시간(분)", fontsize=13)
    plt.xticks(rotation=45, fontsize=13)
    plt.yticks(fontsize=13)
    for i, col in enumerate(cause_2_pivot.columns):
        if col in jehoek_cols:
            container = ax.containers[i]
            labels = [col if val > 0 else "" for val in container.datavalues]
            ax.bar_label(container, labels=labels, fontsize=10, label_type="center")
    plt.tight_layout()
    plt.savefig(f"output/{label.replace('/', '')}_중분류별.png", dpi=150)
    plt.show()

    jehoek = day_df[day_df["중분류"] == "계획정지"]
    jehoek = jehoek.groupby("소분류", as_index=False)["정지분"].sum().rename(columns={"정지분": "비가동시간"})
    jehoek = jehoek.sort_values("비가동시간", ascending=False).head(5)
    total = day_df["정지분"].sum()
    jehoek_total = day_df[day_df["중분류"] == "계획정지"]["정지분"].sum()
    jehoek["전체비율(%)"] = (jehoek["비가동시간"] / total * 100).round(1)
    jehoek["계획정지내비율(%)"] = (jehoek["비가동시간"] / jehoek_total * 100).round(1)

    print("\n" + "=" * 80)
    print(f"{label} 계획정지 상위 5개 소분류")
    print("=" * 80)
    for _, row in jehoek.iterrows():
        print(f"{row['소분류']:25} {row['비가동시간']:10.0f}분 (전체 {row['전체비율(%)']:5.1f}% / 계획정지내 {row['계획정지내비율(%)']:5.1f}%)")
    print("=" * 80 + "\n")