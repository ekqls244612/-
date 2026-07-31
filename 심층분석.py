import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import cm
import matplotlib.font_manager as fm
import numpy as np

for f in fm.fontManager.ttflist:
    if "Malgun" in f.name or "맑은" in f.name:
        plt.rcParams["font.family"] = f.name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig")
df = df[df["구분"] == "정지"]

전체합 = df.groupby("중분류")["정지분"].sum().nlargest(10)
공통순서 = ["계획정지"] + [c for c in 전체합.index if c != "계획정지"]
color_map = {cause: cm.tab10(i) for i, cause in enumerate(공통순서)}

for date, label in [("2026-04-24", "4/24(금)"), ("2026-04-30", "4/30(목)")]:
    day_df = df[df["작업일자"] == date]

    detail = day_df.groupby(["대분류", "중분류", "소분류"], as_index=False)["정지분"].sum()
    detail = detail.rename(columns={"정지분": "비가동시간"}).sort_values("비가동시간", ascending=False)
    detail.to_csv(f"output/{label.replace('/', '')}_대분류중분류소분류.csv", index=False, encoding="utf-8-sig")

    cause_1 = day_df[day_df["중분류"].isin(공통순서)]
    cause_1_pivot = cause_1.groupby(["대분류", "중분류"], as_index=False)["정지분"].sum().pivot_table(index="대분류", columns="중분류",
                                                                                             values="정지분",
                                                                                             aggfunc="sum",
                                                                                             fill_value=0)
    대분류순서 = ["계획정지", "금형∙재료 교환", "설비∙부품 수리", "기타"]
    cause_1_pivot = cause_1_pivot.reindex(index=대분류순서, columns=공통순서, fill_value=0)

    plt.figure(figsize=(16, 4))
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

    plt.figure(figsize=(16, 4))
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

df_all2 = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig")

order = {
    "생산1팀": ["TF03","TF85","TF83","TF06","TF105","TF95","TF98","TF71","TF09","TF01","TF101","TF84","TF05","TF64","TF103","TF86","TF10","TF73","TF02","TF63","TF93","TF04","TF97","TF91","TF66","TF07","TF74","TF89"],
    "생산2팀": ["TF77","TF21","TF65","TF87","TF104","TF75","TF70","TF94","TF26","TF96","TF72","TF22","TF109","TF81","TF88","TF17","TF82","TF67","TF68","TF24","TF20","TF14","TF61","TF102","TF107","TF106","TF15","TF99","TF69","TF33","TF18","TF62","TF90"]
}

jehoek_all = df_all2[(df_all2["구분"] == "정지") & (df_all2["중분류"] == "계획정지")]
top8_소분류 = jehoek_all.groupby("소분류")["정지분"].sum().nlargest(8).index.tolist()
소분류_color = {c: cm.tab10(i) for i, c in enumerate(top8_소분류)}

for team_name in ["생산1팀", "생산2팀"]:
    team_df = df_all2[df_all2["부서"] == team_name]
    total = team_df.groupby("설비")[["가동분", "정지분"]].sum().reindex(order[team_name])
    denom = total["가동분"] + total["정지분"]

    jehoek = team_df[(team_df["구분"] == "정지") & (team_df["중분류"] == "계획정지")]
    sub_pivot = jehoek.groupby(["설비", "소분류"])["정지분"].sum().unstack(fill_value=0)
    sub_pivot = sub_pivot.reindex(columns=top8_소분류, fill_value=0)
    sub_pivot["기타"] = jehoek.groupby("설비")["정지분"].sum() - sub_pivot.sum(axis=1)
    sub_pivot = sub_pivot.reindex(order[team_name], fill_value=0)
    for col in top8_소분류 + ["기타"]:
        sub_pivot[col] = sub_pivot[col] / denom * 100

    plt.figure(figsize=(18, 3.5))
    bottom = np.zeros(len(sub_pivot))
    for col in top8_소분류:
        plt.bar(sub_pivot.index, sub_pivot[col], bottom=bottom, label=col, color=소분류_color[col])
        bottom += sub_pivot[col].values
    plt.bar(sub_pivot.index, sub_pivot["기타"], bottom=bottom, label="기타"

            , color="lightgray")

    plt.title(f"{team_name} 설비별 계획정지 비가동률", fontsize=20, fontweight="bold")
    plt.xlabel("설비", fontsize=13)
    plt.ylabel("비가동률(%)", fontsize=13)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(sub_pivot) - 0.5)
    plt.legend(title="소분류", fontsize=11, title_fontsize=12, bbox_to_anchor=(1.01, 1), loc="upper left")
    plt.tight_layout()
    plt.show()