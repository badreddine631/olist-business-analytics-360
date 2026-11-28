"""Generate the diagnostics chart directly from the audited coverage."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw_coverage(records, path):
    coverage = [row for row in records if row["table"] == "orders" and row["column"] == "order_purchase_timestamp"]
    if not coverage:
        return
    colors = ["#d57a46" if row["partial_observed_boundary"] else "#314c72" for row in coverage]
    months = [row["month"] for row in coverage]
    figure, (top, bottom) = plt.subplots(2, 1, figsize=(10, 5.8), sharex=True, layout="constrained",
                                       gridspec_kw={"height_ratios": [2, 1]})
    top.bar(months, [row["rows"] for row in coverage], color=colors)
    top.set_title("Cobertura observada de las compras en el archivo de pedidos", loc="left", weight="bold")
    top.set_ylabel("Registros")
    bottom.bar(months, [row["observed_days"] for row in coverage], color=colors)
    bottom.set_ylabel("Días con registros")
    bottom.set_xticks(range(0, len(months), 2), months[::2], rotation=40, ha="right")
    bottom.set_xlabel("En naranja, meses truncados según la primera y la última fecha observadas.")
    for axis in (top, bottom):
        axis.grid(axis="y", alpha=.22)
        axis.set_axisbelow(True)
        axis.spines[["top", "right"]].set_visible(False)
    figure.savefig(path, dpi=150, metadata={"Software": "Olist Phase 01 diagnostics"})
    plt.close(figure)
