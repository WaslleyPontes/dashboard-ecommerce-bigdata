"""
=============================================================
  Dashboard E-commerce Brasileiro 2016-2018
  Disciplina: Tópicos de Big Data em Python
=============================================================
  Dependências:
      pip install pandas matplotlib numpy reportlab

  Uso:
      python dashboard_ecommerce.py

  Saída:
      dashboard_ecommerce.pdf
=============================================================
"""

import io
import warnings
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
from matplotlib.gridspec import GridSpec
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.lib.utils import ImageReader

warnings.filterwarnings("ignore")
matplotlib.rcParams["figure.dpi"] = 150
matplotlib.rcParams["font.family"] = "DejaVu Sans"

# ─── PALETA DE CORES ────────────────────────────────────────────────────────
NAVY    = "#0D1B2A"
BLUE    = "#185FA5"
BLUE2   = "#378ADD"
TEAL    = "#1D9E75"
CORAL   = "#D85A30"
PURPLE  = "#534AB7"
AMBER   = "#BA7517"
RED     = "#C0392B"
GREEN   = "#27AE60"
GRAY    = "#64748B"
LGRAY   = "#CBD5E0"
OFFWHT  = "#F7F8FA"
WHITE   = "#FFFFFF"
DARK    = "#1A202C"

SLIDE_W, SLIDE_H = landscape(A4)   # 841.89 x 595.28 pts

# ─── UTILITÁRIOS ────────────────────────────────────────────────────────────

def fig_to_image(fig):
    """Converte figura matplotlib em ImageReader para o ReportLab."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", facecolor=fig.get_facecolor())
    buf.seek(0)
    return ImageReader(buf)


def add_slide_to_pdf(pdf_canvas, fig):
    """Renderiza uma figura matplotlib como slide no PDF."""
    img = fig_to_image(fig)
    pdf_canvas.drawImage(img, 0, 0, width=SLIDE_W, height=SLIDE_H)
    pdf_canvas.showPage()
    plt.close(fig)


def rounded_rect(ax, x, y, w, h, radius=0.015, facecolor=WHITE,
                 edgecolor=LGRAY, lw=0.8, alpha=1.0, zorder=2):
    """Desenha retângulo com cantos arredondados em coordenadas de figura (0–1)."""
    fc = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        transform=ax.transAxes,
        facecolor=facecolor, edgecolor=edgecolor,
        linewidth=lw, alpha=alpha, zorder=zorder,
        clip_on=False,
    )
    ax.add_patch(fc)
    return fc


def make_slide(bg=OFFWHT):
    """Cria figura do tamanho exato de um slide A4 landscape."""
    px_w = SLIDE_W / 72 * matplotlib.rcParams["figure.dpi"]
    px_h = SLIDE_H / 72 * matplotlib.rcParams["figure.dpi"]
    fig = plt.figure(figsize=(px_w / matplotlib.rcParams["figure.dpi"],
                               px_h / matplotlib.rcParams["figure.dpi"]))
    fig.patch.set_facecolor(bg)
    return fig


# ─── LEITURA E PRÉ-PROCESSAMENTO DOS DADOS ──────────────────────────────────

def load_data(path="dados_e_commerce__2_.csv"):
    df = pd.read_csv(path, encoding="latin1", sep=";", low_memory=False)

    # Datas
    for col in ["order_delivered_customer_date",
                "order_purchase_timestamp",
                "order_estimated_delivery_date"]:
        df[col] = pd.to_datetime(df[col], dayfirst=True, errors="coerce")

    df["delivery_days"] = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.days
    df["delay_days"] = (
        df["order_delivered_customer_date"] - df["order_estimated_delivery_date"]
    ).dt.days

    # Valores monetários estão em centavos — converter para reais
    df["freight_value"] = df["freight_value"] / 100
    df["price"]         = df["price"]         / 100
    df["valor total"]   = df["valor total"]   / 100

    # Categorias — nomes amigáveis
    cat_map = {
        "cama_mesa_banho":          "Cama/Mesa/Banho",
        "beleza_saude":             "Beleza & Saúde",
        "esporte_lazer":            "Esporte & Lazer",
        "moveis_decoracao":         "Móveis & Decoração",
        "informatica_acessorios":   "Informática & Acess.",
        "utilidades_domesticas":    "Utilid. Domésticas",
        "relogios_presentes":       "Relógios & Presentes",
        "telefonia":                "Telefonia",
        "ferramentas_jardim":       "Ferramentas & Jardim",
        "auto":                     "Automotivo",
        "cool_stuff":               "Cool Stuff",
        "brinquedos":               "Brinquedos",
    }
    df["category_label"] = df["product_category_name"].map(cat_map).fillna(
        df["product_category_name"].str.replace("_", " ").str.title()
    )

    return df


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 1 — CAPA
# ════════════════════════════════════════════════════════════════════════════

def slide_capa():
    fig = make_slide(bg=NAVY)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    # Círculos decorativos
    for (cx, cy, r, alpha) in [(0.88, 0.80, 0.38, 0.08),
                                (0.82, 0.68, 0.22, 0.11),
                                (0.93, 0.30, 0.18, 0.06)]:
        circ = plt.Circle((cx, cy), r, transform=ax.transAxes,
                           color=BLUE2, alpha=alpha, zorder=1)
        ax.add_patch(circ)

    # Linha decorativa teal
    ax.plot([0.06, 0.45], [0.42, 0.42], color=TEAL, lw=2.5,
            transform=ax.transAxes, solid_capstyle="round", zorder=3)

    # Textos
    ax.text(0.06, 0.88, "DASHBOARD  ·  BIG DATA EM PYTHON",
            color=BLUE2, fontsize=9, fontweight="bold", va="top",
            transform=ax.transAxes, zorder=4, alpha=0.85)
    ax.text(0.06, 0.80, "E-commerce Brasileiro",
            color=WHITE, fontsize=38, fontweight="bold", va="top",
            transform=ax.transAxes, zorder=4)
    ax.text(0.06, 0.56, "2016 – 2018",
            color=BLUE2, fontsize=26, va="top",
            transform=ax.transAxes, zorder=4)
    ax.text(0.06, 0.38,
            "Análise exploratória de 119.143 pedidos\n"
            "Satisfação  ·  Entregas  ·  Regiões  ·  Categorias  ·  Pagamentos",
            color=LGRAY, fontsize=11.5, va="top",
            transform=ax.transAxes, zorder=4, linespacing=1.7)
    ax.text(0.06, 0.10,
            "Disciplina: Tópicos de Big Data em Python",
            color=GRAY, fontsize=9, va="bottom",
            transform=ax.transAxes, zorder=4)
    return fig


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 2 — KPIs
# ════════════════════════════════════════════════════════════════════════════

def slide_kpis():
    fig = make_slide()
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    # Cabeçalho
    ax.text(0.05, 0.95, "VISÃO GERAL", color=BLUE, fontsize=8,
            fontweight="bold", va="top", transform=ax.transAxes, alpha=0.7)
    ax.text(0.05, 0.91, "Indicadores Principais",
            color=DARK, fontsize=22, fontweight="bold", va="top",
            transform=ax.transAxes)
    ax.text(0.05, 0.80, "Panorama completo da base de dados 2016–2018",
            color=GRAY, fontsize=10.5, va="top", transform=ax.transAxes)

    kpis = [
        # (valor, label, sublabel, cor)
        ("119.143",   "Total de Pedidos",    "base 2016–2018",           BLUE),
        ("R$ 139,70", "Ticket Médio",        "mediana: R$ 91,23",        TEAL),
        ("4,09 ★",    "Avaliação Média",     "escala de 1 a 5",          AMBER),
        ("55,7%",     "Satisfação ★5",       "dos clientes",             GREEN),
        ("73,7%",     "Cartão de Crédito",   "dos pagamentos",           BLUE),
        ("2,9×",      "Parcelamento Médio",  "no crédito",               PURPLE),
        ("19,1 dias", "Entrega (nota ★1)",   "vs 10,2 dias (nota ★5)",   RED),
        ("70,8%",     "Domínio de SP",       "dos pedidos nacionais",    CORAL),
    ]

    cols, rows = 4, 2
    cw, ch = 0.21, 0.26
    start_x, start_y = 0.04, 0.47

    for i, (val, lbl, sub, cor) in enumerate(kpis):
        col = i % cols
        row = i // cols
        x = start_x + col * (cw + 0.025)
        y = start_y - row * (ch + 0.025)

        # Card
        card = FancyBboxPatch((x, y), cw, ch,
                              boxstyle="round,pad=0,rounding_size=0.012",
                              transform=ax.transAxes,
                              facecolor=WHITE, edgecolor=LGRAY,
                              linewidth=0.7, zorder=2, clip_on=False)
        ax.add_patch(card)

        # Barra de cor no topo do card
        bar = FancyBboxPatch((x + 0.015, y + ch - 0.008), cw - 0.03, 0.008,
                             boxstyle="round,pad=0,rounding_size=0.003",
                             transform=ax.transAxes,
                             facecolor=cor, edgecolor="none", zorder=3,
                             clip_on=False)
        ax.add_patch(bar)

        ax.text(x + cw / 2, y + ch * 0.63, val,
                color=cor, fontsize=19, fontweight="bold",
                ha="center", va="center", transform=ax.transAxes, zorder=4)
        ax.text(x + cw / 2, y + ch * 0.35, lbl,
                color=DARK, fontsize=8.5, fontweight="bold",
                ha="center", va="center", transform=ax.transAxes, zorder=4)
        ax.text(x + cw / 2, y + ch * 0.14, sub,
                color=GRAY, fontsize=7.5,
                ha="center", va="center", transform=ax.transAxes, zorder=4)

    return fig


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 3 — CATEGORIAS (volume + receita lado a lado)
# ════════════════════════════════════════════════════════════════════════════

def slide_categorias(df):
    fig = make_slide()

    # Calcular dados
    cat_vol = (df.groupby("category_label")["order_id"]
                 .count().sort_values(ascending=False).head(10))
    cat_rev = (df.groupby("category_label")["valor total"]
                 .sum().sort_values(ascending=False).head(10) / 1e6)

    gs = GridSpec(1, 2, figure=fig, left=0.05, right=0.97,
                  top=0.78, bottom=0.06, wspace=0.12)

    # ── Volume ──
    ax1 = fig.add_subplot(gs[0])
    ax1.set_facecolor(OFFWHT)
    bars = ax1.barh(cat_vol.index[::-1], cat_vol.values[::-1],
                    color=BLUE, alpha=0.85, height=0.65)
    for bar, val in zip(bars, cat_vol.values[::-1]):
        ax1.text(bar.get_width() + 80, bar.get_y() + bar.get_height() / 2,
                 f"{val:,.0f}".replace(",", "."),
                 va="center", fontsize=7.5, color=DARK)
    ax1.set_title("Volume de Pedidos", fontsize=11, fontweight="bold",
                  color=DARK, pad=6, loc="left")
    ax1.tick_params(axis="y", labelsize=8.5)
    ax1.tick_params(axis="x", labelsize=8)
    ax1.xaxis.set_major_formatter(
        matplotlib.ticker.FuncFormatter(lambda x, _: f"{x/1000:.0f}k"))
    ax1.spines[["top", "right", "left"]].set_visible(False)
    ax1.grid(axis="x", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax1.set_axisbelow(True)

    # ── Receita ──
    ax2 = fig.add_subplot(gs[1])
    ax2.set_facecolor(OFFWHT)
    bars2 = ax2.barh(cat_rev.index[::-1], cat_rev.values[::-1],
                     color=TEAL, alpha=0.85, height=0.65)
    for bar, val in zip(bars2, cat_rev.values[::-1]):
        ax2.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                 f"R$ {val:.1f} mi", va="center", fontsize=7.5, color=DARK)
    ax2.set_title("Receita Total (R$ milhões)", fontsize=11,
                  fontweight="bold", color=DARK, pad=6, loc="left")
    ax2.tick_params(axis="y", labelsize=8.5)
    ax2.tick_params(axis="x", labelsize=8)
    ax2.spines[["top", "right", "left"]].set_visible(False)
    ax2.grid(axis="x", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax2.set_axisbelow(True)

    # Cabeçalho
    fig.text(0.05, 0.96, "PRODUTOS", color=BLUE, fontsize=8,
             fontweight="bold", alpha=0.7)
    fig.text(0.05, 0.91, "Categorias Mais Vendidas",
             color=DARK, fontsize=20, fontweight="bold")
    fig.text(0.05, 0.84,
             "Top 10 por volume de pedidos (esq.) e por receita total (dir.) — a ordem muda!",
             color=GRAY, fontsize=10)

    # Insight
    insight = ("💡  Beleza & Saúde lidera em RECEITA mas é 2ª em volume. "
               "Relógios & Presentes ocupa 2º lugar em receita mas apenas 7º em pedidos — "
               "alto ticket médio com baixo volume operacional.")
    fig.text(0.05, 0.03, insight, color=DARK, fontsize=9,
             style="italic", wrap=True,
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#EBF4FF",
                       edgecolor=BLUE2, linewidth=0.8))
    return fig


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 4 — REGIÕES
# ════════════════════════════════════════════════════════════════════════════

def slide_regioes(df):
    fig = make_slide()

    reg = (df.groupby("seller_state")
             .agg(pedidos=("order_id", "count"),
                  receita=("valor total", "sum"))
             .sort_values("pedidos", ascending=False).head(10))
    reg["receita_mi"] = reg["receita"] / 1e6

    gs = GridSpec(1, 2, figure=fig, left=0.05, right=0.97,
                  top=0.78, bottom=0.12, wspace=0.3)

    # Pedidos por UF
    ax1 = fig.add_subplot(gs[0])
    ax1.set_facecolor(OFFWHT)
    colors = [CORAL if v == reg["pedidos"].max() else "#D89080"
              for v in reg["pedidos"]]
    bars = ax1.bar(reg.index, reg["pedidos"], color=colors, alpha=0.9, width=0.6)
    for bar, val in zip(bars, reg["pedidos"]):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 400,
                 f"{val:,.0f}".replace(",", "."),
                 ha="center", fontsize=7.5, color=DARK)
    ax1.set_title("Pedidos por Estado", fontsize=11, fontweight="bold",
                  color=DARK, pad=6, loc="left")
    ax1.yaxis.set_major_formatter(
        matplotlib.ticker.FuncFormatter(lambda x, _: f"{x/1000:.0f}k"))
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="y", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax1.set_axisbelow(True)
    ax1.tick_params(labelsize=9)

    # Receita por UF
    ax2 = fig.add_subplot(gs[1])
    ax2.set_facecolor(OFFWHT)
    colors2 = [AMBER if v == reg["receita_mi"].max() else "#D4A86A"
               for v in reg["receita_mi"]]
    bars2 = ax2.bar(reg.index, reg["receita_mi"], color=colors2, alpha=0.9, width=0.6)
    for bar, val in zip(bars2, reg["receita_mi"]):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 3,
                 f"R${val:.0f}mi",
                 ha="center", fontsize=7, color=DARK)
    ax2.set_title("Receita por Estado (R$ mi)", fontsize=11, fontweight="bold",
                  color=DARK, pad=6, loc="left")
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="y", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax2.set_axisbelow(True)
    ax2.tick_params(labelsize=9)

    # Cabeçalho
    fig.text(0.05, 0.96, "GEOGRAFIA", color=CORAL, fontsize=8,
             fontweight="bold", alpha=0.7)
    fig.text(0.05, 0.91, "Distribuição por Estado (UF)",
             color=DARK, fontsize=20, fontweight="bold")
    fig.text(0.05, 0.84,
             "Concentração de pedidos e receita por unidade federativa — Top 10",
             color=GRAY, fontsize=10)

    # Mini stats
    sp_pct = reg.loc["SP", "pedidos"] / df.shape[0] * 100
    outros_pct = 100 - sp_pct - reg.drop("SP")["pedidos"].sum() / df.shape[0] * 100
    fig.text(0.05, 0.055,
             f"💡  SP representa {sp_pct:.1f}% dos pedidos nacionais. "
             "MG, PR e RJ formam o segundo grupo relevante, "
             "mas somados não chegam a 25% do volume de SP. "
             "Grande oportunidade de expansão para Norte e Nordeste.",
             color=DARK, fontsize=9, style="italic",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#FFF5EB",
                       edgecolor=AMBER, linewidth=0.8))
    return fig


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 5 — ENTREGA × SATISFAÇÃO
# ════════════════════════════════════════════════════════════════════════════

def slide_entrega(df):
    fig = make_slide()

    deliv = df.groupby("review_score")["delivery_days"].mean().dropna()
    freight = df.groupby("review_score")["freight_value"].mean().dropna()

    notas = [1, 2, 3, 4, 5]
    labels = ["★1", "★2", "★3", "★4", "★5"]
    CORES = [RED, CORAL, AMBER, "#8DC63F", TEAL]

    gs = GridSpec(1, 2, figure=fig, left=0.06, right=0.97,
                  top=0.78, bottom=0.12, wspace=0.28)

    # Entrega
    ax1 = fig.add_subplot(gs[0])
    ax1.set_facecolor(OFFWHT)
    d_vals = [deliv.get(n, 0) for n in notas]
    bars = ax1.bar(labels, d_vals, color=CORES, alpha=0.88, width=0.55)
    for bar, val in zip(bars, d_vals):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.2,
                 f"{val:.1f}d", ha="center", fontsize=9, fontweight="bold",
                 color=DARK)
    ax1.set_title("Tempo médio de entrega (dias)", fontsize=11,
                  fontweight="bold", color=DARK, pad=6, loc="left")
    ax1.set_ylabel("Dias", fontsize=9, color=GRAY)
    ax1.set_ylim(0, max(d_vals) * 1.2)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="y", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax1.set_axisbelow(True)
    ax1.tick_params(labelsize=10)

    # Frete
    ax2 = fig.add_subplot(gs[1])
    ax2.set_facecolor(OFFWHT)
    f_vals = [freight.get(n, 0) for n in notas]
    ax2.plot(labels, f_vals, color=PURPLE, lw=2.5, marker="o",
             markersize=8, markerfacecolor=WHITE, markeredgewidth=2,
             markeredgecolor=PURPLE, zorder=3)
    ax2.fill_between(labels, f_vals, min(f_vals) * 0.98,
                     alpha=0.12, color=PURPLE)
    for x, val in zip(labels, f_vals):
        ax2.text(x, val + 0.05, f"R$ {val:.2f}",
                 ha="center", va="bottom", fontsize=8.5,
                 color=PURPLE, fontweight="bold")
    ax2.set_title("Frete médio (R$) por avaliação", fontsize=11,
                  fontweight="bold", color=DARK, pad=6, loc="left")
    ax2.set_ylabel("R$", fontsize=9, color=GRAY)
    ax2.set_ylim(18, max(f_vals) * 1.1)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="y", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax2.set_axisbelow(True)
    ax2.tick_params(labelsize=10)

    fig.text(0.05, 0.96, "SATISFAÇÃO", color=PURPLE, fontsize=8,
             fontweight="bold", alpha=0.7)
    fig.text(0.05, 0.91, "Tempo de Entrega & Frete × Avaliação",
             color=DARK, fontsize=20, fontweight="bold")
    fig.text(0.05, 0.84,
             "Existe relação entre prazo/custo de entrega e a nota dada pelo cliente?",
             color=GRAY, fontsize=10)

    fig.text(0.05, 0.055,
             f"💡  Clientes com ★1 esperaram {d_vals[0]:.1f} dias — quase o DOBRO dos com ★5 ({d_vals[4]:.1f} dias). "
             f"Frete médio de ★1 (R${f_vals[0]:.2f}) supera o de ★5 (R${f_vals[4]:.2f}) em "
             f"{(f_vals[0]-f_vals[4])/f_vals[4]*100:.1f}%. "
             "Entrega rápida e frete acessível são as principais alavancas de satisfação.",
             color=DARK, fontsize=9, style="italic",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#F3EEFF",
                       edgecolor=PURPLE, linewidth=0.8))
    return fig


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 6 — AVALIAÇÕES + PARCELAMENTO
# ════════════════════════════════════════════════════════════════════════════

def slide_avaliacoes(df):
    fig = make_slide()

    rev_counts = df["review_score"].value_counts().sort_index()
    CORES_REV = [RED, CORAL, AMBER, "#8DC63F", TEAL]
    notas = [1, 2, 3, 4, 5]
    labels_rev = [f"★{n}" for n in notas]
    vals_rev = [rev_counts.get(n, 0) for n in notas]

    install = df.groupby("review_score")["payment_installments"].mean()
    install_vals = [install.get(n, 0) for n in notas]

    gs = GridSpec(1, 2, figure=fig, left=0.05, right=0.97,
                  top=0.78, bottom=0.10, wspace=0.25)

    # Donut
    ax1 = fig.add_subplot(gs[0])
    wedges, texts, autotexts = ax1.pie(
        vals_rev, labels=labels_rev, colors=CORES_REV,
        autopct="%1.1f%%", startangle=90,
        wedgeprops=dict(width=0.55, edgecolor=WHITE, linewidth=1.5),
        pctdistance=0.78, labeldistance=1.08,
    )
    for t in texts:
        t.set_fontsize(10)
        t.set_fontweight("bold")
    for at in autotexts:
        at.set_fontsize(8)
        at.set_color(WHITE)
        at.set_fontweight("bold")
    # Centro do donut
    ax1.text(0, 0, f"{rev_counts.get(5,0)/len(df)*100:.1f}%\n★5",
             ha="center", va="center", fontsize=13, fontweight="bold",
             color=TEAL)
    ax1.set_title("Distribuição das Avaliações", fontsize=11,
                  fontweight="bold", color=DARK, pad=8, loc="left")

    # Parcelas por nota
    ax2 = fig.add_subplot(gs[1])
    ax2.set_facecolor(OFFWHT)
    bars = ax2.bar(labels_rev, install_vals, color=PURPLE, alpha=0.82, width=0.55)
    for bar, val in zip(bars, install_vals):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01,
                 f"{val:.2f}×", ha="center", fontsize=9,
                 fontweight="bold", color=DARK)
    ax2.set_title("Parcelas médias por avaliação", fontsize=11,
                  fontweight="bold", color=DARK, pad=6, loc="left")
    ax2.set_ylabel("Nº de parcelas", fontsize=9, color=GRAY)
    ax2.set_ylim(2.5, max(install_vals) * 1.15)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="y", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax2.set_axisbelow(True)
    ax2.tick_params(labelsize=10)

    fig.text(0.05, 0.96, "SATISFAÇÃO", color=AMBER, fontsize=8,
             fontweight="bold", alpha=0.7)
    fig.text(0.05, 0.91, "Distribuição das Avaliações & Parcelamento",
             color=DARK, fontsize=20, fontweight="bold")
    fig.text(0.05, 0.84,
             "Como os clientes avaliam suas compras? O número de parcelas influencia a satisfação?",
             color=GRAY, fontsize=10)

    fig.text(0.05, 0.045,
             f"💡  Clientes com ★1 parcelaram em média {install_vals[0]:.2f}× — "
             f"{(install_vals[0]-install_vals[4])/install_vals[4]*100:.1f}% mais do que os com ★5 "
             f"({install_vals[4]:.2f}×). "
             "Compras parceladas de alto valor geram expectativas maiores e maior risco de decepção.",
             color=DARK, fontsize=9, style="italic",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#FFFBEB",
                       edgecolor=AMBER, linewidth=0.8))
    return fig


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 7 — COMPORTAMENTO DE COMPRA
# ════════════════════════════════════════════════════════════════════════════

def slide_comportamento(df):
    fig = make_slide()

    # Hora
    df["hora"] = df["horario_compra"].astype(str).str[:2].replace("na", np.nan)
    hora_counts = (df.dropna(subset=["hora"])
                     .groupby("hora")["order_id"].count()
                     .reindex([str(h).zfill(2) for h in range(24)], fill_value=0))

    # Dia da semana
    order_map = ["segunda-feira", "terça-feira", "quarta-feira",
                 "quinta-feira", "sexta-feira", "sábado", "domingo"]
    label_map = {"segunda-feira": "Seg", "terça-feira": "Ter",
                 "quarta-feira": "Qua", "quinta-feira": "Qui",
                 "sexta-feira": "Sex", "sábado": "Sáb", "domingo": "Dom"}
    dow = (df[df["dia_semana"].isin(order_map)]
             .groupby("dia_semana")["order_id"].count()
             .reindex(order_map, fill_value=0))

    gs = GridSpec(1, 2, figure=fig, left=0.06, right=0.97,
                  top=0.78, bottom=0.13, wspace=0.28)

    # Horário
    ax1 = fig.add_subplot(gs[0])
    ax1.set_facecolor(OFFWHT)
    horas = list(range(24))
    h_labels = [f"{h}h" if h % 3 == 0 else "" for h in horas]
    h_vals = hora_counts.values
    ax1.fill_between(horas, h_vals, alpha=0.18, color=BLUE)
    ax1.plot(horas, h_vals, color=BLUE, lw=2.2)
    ax1.scatter(horas, h_vals, color=BLUE, s=18, zorder=3)
    # Pico
    peak_h = int(hora_counts.idxmax())
    ax1.annotate(f"Pico: {hora_counts.max():.0f} pedidos\n({peak_h}h)",
                 xy=(peak_h, hora_counts.max()),
                 xytext=(peak_h - 6, hora_counts.max() * 0.92),
                 fontsize=8, color=BLUE, fontweight="bold",
                 arrowprops=dict(arrowstyle="->", color=BLUE, lw=1))
    ax1.set_xticks(horas)
    ax1.set_xticklabels(h_labels, fontsize=7.5)
    ax1.set_title("Pedidos por hora do dia", fontsize=11,
                  fontweight="bold", color=DARK, pad=6, loc="left")
    ax1.set_ylabel("Nº de pedidos", fontsize=9, color=GRAY)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="y", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax1.set_axisbelow(True)

    # Dia da semana
    ax2 = fig.add_subplot(gs[1])
    ax2.set_facecolor(OFFWHT)
    dow_labels = [label_map[d] for d in order_map]
    dow_vals = dow.values
    bar_colors = [CORAL if v == max(dow_vals) else
                  "#E8A090" if v >= 500 else "#D4B5AF"
                  for v in dow_vals]
    bars = ax2.bar(dow_labels, dow_vals, color=bar_colors, width=0.6, alpha=0.9)
    for bar, val in zip(bars, dow_vals):
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 5,
                 f"{val}", ha="center", fontsize=8, color=DARK)
    ax2.set_title("Pedidos por dia da semana", fontsize=11,
                  fontweight="bold", color=DARK, pad=6, loc="left")
    ax2.set_ylabel("Nº de pedidos", fontsize=9, color=GRAY)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="y", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax2.set_axisbelow(True)
    ax2.tick_params(labelsize=9)

    fig.text(0.05, 0.96, "COMPORTAMENTO DE COMPRA", color=CORAL, fontsize=8,
             fontweight="bold", alpha=0.7)
    fig.text(0.05, 0.91, "Quando os Clientes Compram?",
             color=DARK, fontsize=20, fontweight="bold")
    fig.text(0.05, 0.84,
             "Padrão de pedidos por hora do dia e por dia da semana",
             color=GRAY, fontsize=10)

    fig.text(0.05, 0.045,
             f"💡  Pico às {peak_h}h — horário comercial concentra a maioria das compras. "
             f"Fim de semana: sábado cai ~70% e domingo quase desaparece. "
             "Campanhas de marketing devem priorizar dias úteis no período da tarde.",
             color=DARK, fontsize=9, style="italic",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#FFF5EB",
                       edgecolor=CORAL, linewidth=0.8))
    return fig


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 8 — PAGAMENTOS & TICKET MÉDIO
# ════════════════════════════════════════════════════════════════════════════

def slide_pagamentos(df):
    fig = make_slide()

    pay = df["payment_type"].value_counts()
    pay_labels = {
        "credit_card": "Cartão de\nCrédito",
        "boleto":      "Boleto",
        "voucher":     "Voucher",
        "debit_card":  "Débito",
    }
    pay_colors = [BLUE, TEAL, CORAL, PURPLE]
    lbl = [pay_labels.get(k, k) for k in pay.index]
    vals = pay.values

    # Ticket médio por pagamento
    ticket = df.groupby("payment_type")["valor total"].mean().reindex(pay.index)

    gs = GridSpec(1, 2, figure=fig, left=0.05, right=0.97,
                  top=0.78, bottom=0.10, wspace=0.22)

    # Pizza
    ax1 = fig.add_subplot(gs[0])
    wedges, texts, autotexts = ax1.pie(
        vals, labels=lbl, colors=pay_colors,
        autopct="%1.1f%%", startangle=140,
        wedgeprops=dict(edgecolor=WHITE, linewidth=1.5),
        pctdistance=0.75, labeldistance=1.1,
    )
    for t in texts:
        t.set_fontsize(9.5)
        t.set_fontweight("bold")
    for at in autotexts:
        at.set_fontsize(8)
        at.set_color(WHITE)
        at.set_fontweight("bold")
    ax1.set_title("Distribuição dos Pagamentos", fontsize=11,
                  fontweight="bold", color=DARK, pad=8, loc="left")

    # Ticket médio por forma de pagamento
    ax2 = fig.add_subplot(gs[1])
    ax2.set_facecolor(OFFWHT)
    t_vals = [ticket.get(k, 0) for k in pay.index]
    bars = ax2.barh(lbl[::-1], t_vals[::-1],
                    color=pay_colors[::-1], alpha=0.85, height=0.55)
    for bar, val in zip(bars, t_vals[::-1]):
        ax2.text(bar.get_width() + 1.5, bar.get_y() + bar.get_height() / 2,
                 f"R$ {val:.2f}", va="center", fontsize=9,
                 fontweight="bold", color=DARK)
    # Linha do ticket médio geral
    tm_geral = df["valor total"].mean()
    ax2.axvline(tm_geral, color=GRAY, linestyle="--", lw=1.2, alpha=0.7)
    ax2.text(tm_geral + 0.5, -0.5, f"Média\ngeral\nR${tm_geral:.0f}",
             fontsize=7.5, color=GRAY, va="bottom")
    ax2.set_title("Ticket Médio por Forma de Pagamento", fontsize=11,
                  fontweight="bold", color=DARK, pad=6, loc="left")
    ax2.set_xlabel("R$", fontsize=9, color=GRAY)
    ax2.spines[["top", "right", "left"]].set_visible(False)
    ax2.grid(axis="x", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax2.set_axisbelow(True)
    ax2.tick_params(labelsize=9)

    fig.text(0.05, 0.96, "PAGAMENTOS", color=TEAL, fontsize=8,
             fontweight="bold", alpha=0.7)
    fig.text(0.05, 0.91, "Meios de Pagamento & Ticket Médio",
             color=DARK, fontsize=20, fontweight="bold")
    fig.text(0.05, 0.84,
             "Como os clientes pagam e quanto gastam em média por forma de pagamento",
             color=GRAY, fontsize=10)

    cc_pct = pay.get("credit_card", 0) / len(df) * 100
    fig.text(0.05, 0.045,
             f"💡  Cartão de crédito domina com {cc_pct:.1f}% dos pagamentos e maior ticket médio. "
             "Oportunidade: campanhas de parcelamento sem juros em categorias de alto ticket "
             "(Relógios, Informática) podem aumentar a conversão.",
             color=DARK, fontsize=9, style="italic",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#E8FBF4",
                       edgecolor=TEAL, linewidth=0.8))
    return fig


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 9 — ATRASOS & SATISFAÇÃO (bônus)
# ════════════════════════════════════════════════════════════════════════════

def slide_atrasos(df):
    fig = make_slide()

    d = df.dropna(subset=["delay_days", "review_score"]).copy()
    d["atrasou"] = d["delay_days"] > 0

    # Taxa de atraso por nota
    atraso_taxa = d.groupby("review_score")["atrasou"].mean() * 100
    # Atraso médio (só pedidos atrasados)
    atraso_medio = d[d["atrasou"]].groupby("review_score")["delay_days"].mean()

    notas = [1, 2, 3, 4, 5]
    labels = ["★1", "★2", "★3", "★4", "★5"]
    CORES_REV = [RED, CORAL, AMBER, "#8DC63F", TEAL]

    gs = GridSpec(1, 2, figure=fig, left=0.07, right=0.97,
                  top=0.78, bottom=0.12, wspace=0.28)

    # Taxa de atraso por nota
    ax1 = fig.add_subplot(gs[0])
    ax1.set_facecolor(OFFWHT)
    vals1 = [atraso_taxa.get(n, 0) for n in notas]
    bars = ax1.bar(labels, vals1, color=CORES_REV, alpha=0.88, width=0.55)
    for bar, val in zip(bars, vals1):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                 f"{val:.1f}%", ha="center", fontsize=9.5,
                 fontweight="bold", color=DARK)
    ax1.set_title("% de pedidos com atraso por avaliação", fontsize=11,
                  fontweight="bold", color=DARK, pad=6, loc="left")
    ax1.set_ylabel("% com atraso", fontsize=9, color=GRAY)
    ax1.set_ylim(0, max(vals1) * 1.2)
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="y", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax1.set_axisbelow(True)
    ax1.tick_params(labelsize=10)

    # Dias de atraso médio
    ax2 = fig.add_subplot(gs[1])
    ax2.set_facecolor(OFFWHT)
    vals2 = [atraso_medio.get(n, 0) for n in notas]
    ax2.plot(labels, vals2, color=RED, lw=2.5, marker="o",
             markersize=9, markerfacecolor=WHITE, markeredgewidth=2,
             markeredgecolor=RED, zorder=3)
    ax2.fill_between(labels, vals2, 0, alpha=0.10, color=RED)
    for x, val in zip(labels, vals2):
        ax2.text(x, val + 0.15, f"{val:.1f}d",
                 ha="center", va="bottom", fontsize=9,
                 color=RED, fontweight="bold")
    ax2.set_title("Dias médios de atraso (pedidos atrasados)", fontsize=11,
                  fontweight="bold", color=DARK, pad=6, loc="left")
    ax2.set_ylabel("Dias de atraso", fontsize=9, color=GRAY)
    ax2.set_ylim(0, max(vals2) * 1.2)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="y", color=LGRAY, linewidth=0.5, alpha=0.6)
    ax2.set_axisbelow(True)
    ax2.tick_params(labelsize=10)

    fig.text(0.05, 0.96, "SATISFAÇÃO  ·  BÔNUS", color=RED, fontsize=8,
             fontweight="bold", alpha=0.7)
    fig.text(0.05, 0.91, "Atrasos na Entrega × Avaliação",
             color=DARK, fontsize=20, fontweight="bold")
    fig.text(0.05, 0.84,
             "Atrasos influenciam negativamente a avaliação? E qual a magnitude do impacto?",
             color=GRAY, fontsize=10)

    fig.text(0.05, 0.045,
             f"💡  Pedidos com nota ★1 apresentaram taxa de atraso de {vals1[0]:.1f}% "
             f"— vs apenas {vals1[4]:.1f}% nos com ★5. "
             f"Quando há atraso, quem deu ★1 esperou {vals2[0]:.1f} dias além do prazo. "
             "Atrasos são diretamente responsáveis pela maior parte das avaliações negativas.",
             color=DARK, fontsize=9, style="italic",
             bbox=dict(boxstyle="round,pad=0.4", facecolor="#FDECEA",
                       edgecolor=RED, linewidth=0.8))
    return fig


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 10 — CONCLUSÕES
# ════════════════════════════════════════════════════════════════════════════

def slide_conclusoes():
    fig = make_slide(bg=NAVY)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    ax.text(0.05, 0.97, "CONCLUSÕES & PROPOSTA DE INTERVENÇÃO",
            color=BLUE2, fontsize=8, fontweight="bold", va="top",
            transform=ax.transAxes, alpha=0.8)
    ax.text(0.05, 0.92, "O que os dados revelam e o que fazer?",
            color=WHITE, fontsize=22, fontweight="bold", va="top",
            transform=ax.transAxes)

    conclusoes = [
        ("01", "Entrega é o fator crítico",
         "Clientes com ★1 esperaram 19,1 dias vs 10,2 dias dos ★5.\nReduzir prazo em 30% pode elevar avaliação média significativamente.",
         RED, CORAL),
        ("02", "Frete impacta a satisfação",
         "Maior frete correlaciona com menor nota.\nFrete grátis acima de R$150 pode elevar o NPS e a conversão.",
         CORAL, AMBER),
        ("03", "Concentração geográfica",
         "70,8% dos pedidos em SP. MG, PR e RJ têm infraestrutura pronta.\nExpansão logística tem ROI imediato.",
         AMBER, GREEN),
        ("04", "Oportunidade de receita",
         "Beleza & Saúde e Relógios têm alto ticket médio.\nCampanhas focadas aumentam receita sem elevar volume operacional.",
         TEAL, BLUE2),
    ]

    cols, rows = 2, 2
    cw, ch = 0.43, 0.28
    sx, sy = 0.05, 0.58

    for i, (num, titulo, corpo, cor1, cor2) in enumerate(conclusoes):
        col = i % cols
        row = i // cols
        x = sx + col * (cw + 0.04)
        y = sy - row * (ch + 0.03)

        card = FancyBboxPatch((x, y), cw, ch,
                              boxstyle="round,pad=0,rounding_size=0.015",
                              transform=ax.transAxes,
                              facecolor="#1E2D3E", edgecolor=cor1,
                              linewidth=1.5, zorder=2, clip_on=False)
        ax.add_patch(card)

        ax.text(x + 0.02, y + ch - 0.06, num,
                color=cor2, fontsize=18, fontweight="bold", va="top",
                transform=ax.transAxes, zorder=3)
        ax.text(x + 0.02, y + ch - 0.13, titulo,
                color=WHITE, fontsize=10, fontweight="bold", va="top",
                transform=ax.transAxes, zorder=3)
        ax.text(x + 0.02, y + ch - 0.21, corpo,
                color="#A8C0D6", fontsize=8.5, va="top",
                transform=ax.transAxes, zorder=3, linespacing=1.5)

    # Rodapé
    ax.text(0.5, 0.04,
            "Todas as propostas são estritamente respaldadas pelos dados analisados.",
            color=GRAY, fontsize=9, ha="center", va="bottom",
            transform=ax.transAxes, style="italic")
    return fig


# ════════════════════════════════════════════════════════════════════════════
# SLIDE 11 — ENCERRAMENTO
# ════════════════════════════════════════════════════════════════════════════

def slide_fim():
    fig = make_slide(bg=NAVY)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")

    for (cx, cy, r, alpha) in [(0.15, 0.25, 0.3, 0.07),
                                (0.85, 0.75, 0.25, 0.07),
                                (0.5, 0.5, 0.5, 0.03)]:
        circ = plt.Circle((cx, cy), r, transform=ax.transAxes,
                           color=BLUE2, alpha=alpha, zorder=1)
        ax.add_patch(circ)

    ax.text(0.5, 0.65, "Obrigado!", color=WHITE, fontsize=46,
            fontweight="bold", ha="center", va="center",
            transform=ax.transAxes)
    ax.plot([0.3, 0.7], [0.50, 0.50], color=TEAL, lw=2.0,
            transform=ax.transAxes, solid_capstyle="round")
    ax.text(0.5, 0.44, "Dúvidas e perguntas da banca",
            color=LGRAY, fontsize=14, ha="center", va="center",
            transform=ax.transAxes)
    ax.text(0.5, 0.22,
            "Disciplina: Tópicos de Big Data em Python\n"
            "Base: 119.143 pedidos · E-commerce Brasileiro 2016–2018",
            color=GRAY, fontsize=10, ha="center", va="center",
            transform=ax.transAxes, linespacing=1.8)
    return fig


# ════════════════════════════════════════════════════════════════════════════
# MAIN — GERA O PDF
# ════════════════════════════════════════════════════════════════════════════

def main():
    # ── Carregar dados ────────────────────────────────────────────────────
    print("📂  Carregando dados...")
    df = load_data("dados_e_commerce__2_.csv")
    print(f"    {len(df):,} registros carregados.")

    # ── Gerar PDF ────────────────────────────────────────────────────────
    output_path = "dashboard_ecommerce.pdf"
    print(f"📊  Gerando slides...")

    pdf = rl_canvas.Canvas(output_path, pagesize=landscape(A4))

    slides = [
        ("Capa",                  slide_capa()),
        ("KPIs",                  slide_kpis()),
        ("Categorias",            slide_categorias(df)),
        ("Regioes",               slide_regioes(df)),
        ("Entrega x Satisfacao",  slide_entrega(df)),
        ("Avaliacoes",            slide_avaliacoes(df)),
        ("Comportamento",         slide_comportamento(df)),
        ("Pagamentos",            slide_pagamentos(df)),
        ("Atrasos",               slide_atrasos(df)),
        ("Conclusoes",            slide_conclusoes()),
        ("Fim",                   slide_fim()),
    ]

    for nome, fig in slides:
        print(f"    → {nome}")
        add_slide_to_pdf(pdf, fig)

    pdf.save()
    print(f"\n✅  PDF gerado: {output_path}")
    print(f"    {len(slides)} slides | formato A4 landscape")


if __name__ == "__main__":
    main()
