// Ventas (transacciones) — BiiVentas
const VDATA = JSON.parse(document.getElementById("ventas-data").textContent);

const V_PRIMARY = "#2b579a";
const V_PALETTE = [
    "#2b579a", "#4f7cc4", "#86a7d8", "#b3c7e6", "#1f3a66",
    "#6b8fc9", "#9db8e0", "#cdd9ec", "#3d5e96", "#7ea0d2",
];

function vBar(id, labels, values, label) {
    const el = document.getElementById(id);
    if (!el) return;
    new Chart(el, {
        type: "bar",
        data: { labels, datasets: [{ label, data: values, backgroundColor: V_PRIMARY }] },
        options: { responsive: true, plugins: { legend: { display: true, position: "bottom", labels: { boxWidth: 12, font: { size: 11 } } } } },
    });
}

function vLine(id, labels, values, label) {
    const el = document.getElementById(id);
    if (!el) return;
    new Chart(el, {
        type: "line",
        data: {
            labels,
            datasets: [{
                label, data: values, borderColor: V_PRIMARY,
                backgroundColor: "rgba(43,87,154,0.10)", fill: true, tension: 0.3,
            }],
        },
        options: { responsive: true, plugins: { legend: { display: true, position: "bottom", labels: { boxWidth: 12, font: { size: 11 } } } } },
    });
}

function vDoughnut(id, labels, values) {
    const el = document.getElementById(id);
    if (!el) return;
    new Chart(el, {
        type: "doughnut",
        data: { labels, datasets: [{ data: values, backgroundColor: V_PALETTE }] },
        options: { responsive: true, plugins: { legend: { position: "right" } } },
    });
}

const pd = VDATA.por_dia || [];
vLine("vChartDia", pd.map(x => x.dia), pd.map(x => x.valor), "Venta ($)");

const tp = VDATA.top_productos || [];
vBar("vChartProd", tp.map(x => x.nombre), tp.map(x => x.valor), "Venta ($)");

const pv = VDATA.por_vendedor || [];
vBar("vChartVend", pv.map(x => x.nombre), pv.map(x => x.valor), "Venta ($)");

const ps = VDATA.por_sucursal || [];
vBar("vChartSuc", ps.map(x => x.nombre), ps.map(x => x.valor), "Venta ($)");

const ptd = VDATA.por_tipo_documento || {};
vDoughnut("vChartTipo", Object.keys(ptd), Object.values(ptd));
