// Dashboard de análisis — BiiVentas
// Lee los datos ya agregados por el backend (json_script) y dibuja los gráficos.
const DATA = JSON.parse(document.getElementById("dashboard-data").textContent);

const PRIMARY = "#2b579a";
const PALETTE = [
    "#2b579a", "#4f7cc4", "#86a7d8", "#b3c7e6", "#1f3a66",
    "#6b8fc9", "#9db8e0", "#cdd9ec", "#3d5e96", "#7ea0d2",
];

function barChart(id, labels, values, label) {
    const el = document.getElementById(id);
    if (!el) return;
    new Chart(el, {
        type: "bar",
        data: { labels, datasets: [{ label, data: values, backgroundColor: PRIMARY }] },
        options: { responsive: true, plugins: { legend: { display: true, position: "bottom", labels: { boxWidth: 12, font: { size: 11 } } } } },
    });
}

function lineChart(id, labels, values, label) {
    const el = document.getElementById(id);
    if (!el) return;
    new Chart(el, {
        type: "line",
        data: {
            labels,
            datasets: [{
                label, data: values, borderColor: PRIMARY,
                backgroundColor: "rgba(43,87,154,0.10)", fill: true, tension: 0.3,
            }],
        },
        options: { responsive: true, plugins: { legend: { display: true, position: "bottom", labels: { boxWidth: 12, font: { size: 11 } } } } },
    });
}

function doughnutChart(id, labels, values) {
    const el = document.getElementById(id);
    if (!el) return;
    new Chart(el, {
        type: "doughnut",
        data: { labels, datasets: [{ data: values, backgroundColor: PALETTE }] },
        options: { responsive: true, plugins: { legend: { position: "right" } } },
    });
}

// 1. Pedidos por mes (línea)
const pm = (DATA.pedidos && DATA.pedidos.por_mes) || [];
lineChart("chartPedidosMes", pm.map(x => x.mes), pm.map(x => x.cantidad), "Cantidad pedida");

// 2. Top productos (barras)
const tp = (DATA.pedidos && DATA.pedidos.top_productos) || [];
barChart("chartTopProductos", tp.map(x => x.nombre), tp.map(x => x.cantidad), "Cantidad");

// 3. Valor inventario por departamento (barras)
const inv = (DATA.inventario && DATA.inventario.valor_por_departamento) || [];
barChart("chartInventario", inv.map(x => x.departamento), inv.map(x => x.valor), "Valor ($)");

// 4. Clientes por provincia (barras)
const cp = (DATA.clientes && DATA.clientes.por_provincia) || {};
barChart("chartClientesProv", Object.keys(cp), Object.values(cp), "Clientes");

// 5. Clientes por grupo (dona)
const cg = (DATA.clientes && DATA.clientes.por_grupo) || {};
doughnutChart("chartClientesGrupo", Object.keys(cg), Object.values(cg));

// 6. Vendedores por provincia (barras)
const vp = (DATA.red && DATA.red.vendedores_por_provincia) || {};
barChart("chartVendedoresProv", Object.keys(vp), Object.values(vp), "Vendedores");
