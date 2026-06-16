// Clientes potenciales — BiiVentas
const CDATA = JSON.parse(document.getElementById("clientes-data").textContent);

const C_PRIMARY = "#2b579a";

function cBar(id, labels, values, label) {
    const el = document.getElementById(id);
    if (!el) return;
    new Chart(el, {
        type: "bar",
        data: { labels, datasets: [{ label, data: values, backgroundColor: C_PRIMARY }] },
        options: {
            responsive: true,
            plugins: {
                legend: { display: true, position: "bottom", labels: { boxWidth: 12, font: { size: 11 } } },
            },
        },
    });
}

const prov = CDATA.potencial_por_provincia || [];
cBar("cChartProv", prov.map(x => x.segmento), prov.map(x => x.sin_comprar), "Clientes sin comprar");

const grupo = CDATA.potencial_por_grupo || [];
cBar("cChartGrupo", grupo.map(x => x.segmento), grupo.map(x => x.sin_comprar), "Clientes sin comprar");
