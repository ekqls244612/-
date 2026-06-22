import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.font_manager as fm
from matplotlib.colors import LinearSegmentedColormap
from mpl_toolkits.axes_grid1 import make_axes_locatable
import numpy as np

for f in fm.fontManager.ttflist:
    if "Malgun" in f.name or "맑은" in f.name:
        plt.rcParams["font.family"] = f.name
        break
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv("data/전처리완료2.csv", encoding="utf-8-sig")
df = df[df["구분"] == "정지"]

cmap_pink = LinearSegmentedColormap.from_list('custom_pink', ['#FFE0EE', '#FFB6D9', '#FF0000'])

for team_name, team_df, figsize in [("생산1팀", df[df["부서"] == "생산1팀"], (14, 9)), ("생산2팀", df[df["부서"] == "생산2팀"], (11, 9))]:
    heatmap = team_df.groupby(["작업자", "설비"], as_index=False)["정지분"].sum()
    pivot = heatmap.pivot_table(index="설비", columns="작업자", values="정지분", aggfunc="sum", fill_value=np.nan)
    pivot = pivot.reindex(index=sorted(pivot.index, key=lambda x: int(''.join(c for c in x if c.isdigit()))))

    fig, ax = plt.subplots(figsize=figsize)
    sns.heatmap(pivot, annot=False, cmap=cmap_pink, ax=ax, cbar=False, mask=pivot.isna())
    pivot_filled = pivot.fillna(0)
    mask_zero = pivot_filled == 0
    sns.heatmap(pivot_filled, annot=False, cmap=["#F0F0F0"], ax=ax, cbar=False, mask=~mask_zero | ~pivot.isna())

    ax.set_xticklabels(ax.get_xticklabels(), fontsize=11, rotation=45, ha="right")
    ax.set_yticklabels(ax.get_yticklabels(), fontsize=12, rotation=0)
    ax.set_xlabel("", fontsize=13)
    ax.set_ylabel("", fontsize=13)
    plt.title(f"{team_name} 작업자별 설비 비가동시간 히트맵", fontsize=20, fontweight="bold")

    divider = make_axes_locatable(ax)
    cax = divider.append_axes("right", size="3%", pad=0.1)
    sm = plt.cm.ScalarMappable(cmap=cmap_pink, norm=plt.Normalize(vmin=pivot.min().min(), vmax=pivot.max().max()))
    cbar = fig.colorbar(sm, cax=cax)
    cbar.set_label("비가동시간(분)", fontsize=13)
    cbar.ax.tick_params(labelsize=13)

    plt.tight_layout()
    plt.savefig(f"output/{team_name}_작업자별_설비_히트맵.png", dpi=150)
    plt.show()

for team_name, team_df in [("생산1팀", df[df["부서"] == "생산1팀"]), ("생산2팀", df[df["부서"] == "생산2팀"])]:
    equip_df = team_df.groupby("설비", as_index=False)["정지분"].sum().rename(columns={"정지분": "비가동시간"})
    equip_df = equip_df.sort_values("비가동시간", ascending=False)

    from matplotlib import cm

    all_mid = team_df.groupby("중분류")["정지분"].sum().nlargest(5).index.tolist()
    color_map = {c: cm.tab10(i) for i, c in enumerate(all_mid)}

    pivot_eq = team_df[team_df["중분류"].isin(all_mid)].groupby(["설비", "중분류"])["정지분"].sum().unstack(fill_value=0)
    pivot_eq = pivot_eq.reindex(columns=all_mid, fill_value=0)
    pivot_eq["기타"] = team_df.groupby("설비")["정지분"].sum() - pivot_eq.sum(axis=1)
    pivot_eq = pivot_eq.loc[equip_df["설비"]]

    plt.figure(figsize=(16, 4))
    bottom = np.zeros(len(pivot_eq))
    for col in all_mid:
        plt.bar(pivot_eq.index, pivot_eq[col], bottom=bottom, label=col, color=color_map[col])
        bottom += pivot_eq[col].values
    plt.bar(pivot_eq.index, pivot_eq["기타"], bottom=bottom, color="lightgray", label="기타")

    plt.title(f"{team_name} 설비별 비가동시간", fontsize=20, fontweight="bold")
    plt.xlabel("설비", fontsize=13)
    plt.ylabel("비가동시간(분)", fontsize=13)
    plt.xticks(rotation=45, fontsize=11)
    plt.yticks(fontsize=13)
    plt.xlim(-0.5, len(pivot_eq) - 0.5)
    plt.legend(title="중분류", fontsize=11, title_fontsize=12, loc="upper right")
    plt.tight_layout()
    plt.show()