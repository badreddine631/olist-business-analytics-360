"""Render three aggregate strategy figures from the same published records."""

from pathlib import Path

from matplotlib.lines import Line2D

from src.analytics.figures import figure, finish, plt

COLORS = {"quick_action": "#156879", "strategic": "#41689a",
          "lower_priority": "#866222", "evidence_conditioned": "#875686"}
LABELS = {"quick_action": "Actuación rápida", "strategic": "Estratégica",
          "lower_priority": "Menor prioridad", "evidence_conditioned": "Condicionada"}


def priority_chart(folder, initiatives):
    fig, axis = figure("Prioridades de la cartera propuesta",
                       "Rúbrica ordinal de 1 a 3 · El color incorpora la condición de datos · IDs en el registro", (10, 5))
    grouped = {}
    for item in initiatives:
        grouped.setdefault((item["effort"], item["impact"]), []).append(item)
    for (effort, impact), items in grouped.items():
        for i, item in enumerate(items):
            x = effort + (i - (len(items) - 1) / 2) * 0.30
            axis.scatter(x, impact, s=78, color=COLORS[item["priority"]], zorder=3)
            axis.annotate(item["id"], (x, impact), xytext=(0, 10), textcoords="offset points", ha="center",
                          fontsize=8, color="#213544")
    axis.set(xticks=[1, 2, 3], yticks=[1, 2, 3], xlim=(0.50, 3.50), ylim=(0.70, 3.43),
             xlabel="Esfuerzo relativo", ylabel="Impacto potencial")
    axis.grid(alpha=0.2)
    fig.subplots_adjust(bottom=0.22)
    axis.legend(handles=[Line2D([], [], marker="o", linestyle="", color=color, label=LABELS[key])
                         for key, color in COLORS.items()], ncols=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5,-0.17))
    finish(fig, folder, "m12_prioridades")


def roadmap_chart(folder, initiatives, roadmap):
    fig, axis = figure("Roadmap de 30, 90 y 180 días",
                       "Horizontes desde el inicio hipotético del programa · Marcador sólido = hito de decisión principal", (10, 6))
    for y, item in enumerate(initiatives[::-1]):
        steps = [step["day"] for step in roadmap if step["initiative_id"] == item["id"]]
        axis.plot(steps, [y] * len(steps), color="#c0cbd2", lw=1.5)
        for day in steps:
            color = COLORS[item["priority"]]
            axis.scatter(day, y, color=color, facecolors=color if day == item["activation_day"] else "white",
                         edgecolors=color, s=92, zorder=3)
    axis.set(xticks=[30,90,180], xlim=(14,195), yticks=range(len(initiatives)),
             yticklabels=[item["id"] for item in initiatives[::-1]], xlabel="Días desde el inicio hipotético")
    finish(fig, folder, "m12_roadmap")


def scenario_chart(folder, rows):
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    fig.text(0.08, 0.94, "Sensibilidad aritmética en cohortes fijas", fontsize=16, weight="bold", color="#213544")
    fig.text(0.08, 0.898, "Valores simulados · D61 marcado en verde · La referencia de cada panel tiene cambio cero",
             fontsize=9, color="#566875")
    info = (
        ("KPI-02", "Flete observado", "change_brl", "Miles de BRL", 1000),
        ("KPI-05", "Retraso por día", "change_pp", "Puntos porcentuales", 1),
        ("KPI-07", "Conversión B2B h90", "change_pp", "Puntos porcentuales", 1),
        ("KPI-30", "Actividad posacuerdo h90", "change_pp", "Puntos porcentuales", 1),
    )
    for axis, (kpi, title, field, units, divisor) in zip(axes.flat, info, strict=True):
        group = sorted((r for r in rows if r["kpi"] == kpi), key=lambda r: r["parameter"])
        changes = [float(r[field]) / divisor for r in group]
        colors = ["#187971" if r["approval"] == "owner_approved_D61" else
                  "#b4bec6" if r["approval"] == "identity_control" else "#78598c" for r in group]
        labels = [str(x["parameter"]) for x in group] if kpi == "KPI-02" else [
            f"{float(x['parameter'])*(100 if x['mode']=='relative' else 1):+g}" for x in group]
        axis.bar(range(len(group)), changes, color=colors)
        axis.axhline(0, color="#435967", lw=0.75)
        axis.set(xticks=range(len(group)), xticklabels=labels, ylabel=units, title=title,
                 xlabel={"KPI-02":"Multiplicador", "KPI-05":"Cambio relativo (%)"}.get(kpi, "Cambio propuesto (pp)"))
        axis.grid(axis="y", alpha=0.22)
    fig.subplots_adjust(left=0.11, right=0.97, top=0.85, bottom=0.09, wspace=0.33, hspace=0.61)
    finish(fig, folder, "m12_escenarios")


def render(folder: Path, initiatives, roadmap, scenarios):
    folder.mkdir(parents=True, exist_ok=True)
    priority_chart(folder, initiatives)
    roadmap_chart(folder, initiatives, roadmap)
    scenario_chart(folder, scenarios)
