
const $ = id => document.getElementById(id);

const set = (id, value) => {
    const element = $(id);
    if (element) element.textContent = value;
};

const charts = {};

// Automatic page navigation

function route() {

    const pages = document.querySelectorAll('main .page');

    let page = location.hash.slice(1) || 'home';

    if (!$(page)) {
        page = 'home';
    }

    pages.forEach(section => {
        section.hidden = section.id !== page;
    });

    document.querySelectorAll('.links a').forEach(a => {
        a.classList.toggle('active', a.hash === '#' + page);
    });

    window.scrollTo(0, 0);

    requestAnimationFrame(() => {
        Object.values(charts).forEach(c => c.resize());
    });
}

window.addEventListener('hashchange', route);

route();

if (window.lucide) {
    lucide.createIcons();
}

// Fetch data

async function get(url) {

    const response = await fetch(url, {
        cache: 'no-store'
    });

    if (!response.ok) {
        throw Error(url);
    }

    return response.json();
}

// Charts

function chart(id, type, labels, data, label) {

    if (!window.Chart || !$(id)) return;

    if (charts[id]) {

        charts[id].data.labels = labels;
        charts[id].data.datasets[0].data = data;
        charts[id].update();

        return;
    }

    charts[id] = new Chart($(id), {

        type,

        data: {
            labels,
            datasets: [{
                label,
                data,
                borderColor: '#54774a',
                backgroundColor: '#9ab58b',
                tension: 0.3
            }]
        },

        options: {
            responsive: true,
            animation: false
        }
    });
}

// Tables

function table(id, rows) {

    const el = $(id);

    if (!el) return;

    el.replaceChildren();

    rows.forEach(values => {

        const tr = el.insertRow();

        values.forEach(value => {
            tr.insertCell().textContent = value;
        });
    });
}

// Analytics

async function reference() {

    try {

        const d = await get('/api/dataset');

        table('dataset-table', d.map(r => [
            r.id,
            r.temperature,
            r.humidity,
            r.soil_moisture,
            r.voltage
        ]));

        const a = await get('/api/analytics');

        set('total', a.total_observations);
        set('maximum', a.maximum_voltage + ' V');
        set('minimum', a.minimum_voltage + ' V');
        set('average', a.average_voltage + ' V');

        const b = a.best_conditions;

        set('best-temperature', b.temperature + ' °C');
        set('best-humidity', b.humidity + ' %');
        set('best-soil', b.soil_moisture + ' %');

        set(
            'best',
            'Highest voltage in the reference dataset: ' + b.voltage + ' V'
        );

    } catch (error) {

        set('best', 'Reference data unavailable');
        console.error(error);
    }
}

// Arduino status

function waiting(message) {

    set('status', message);
    set('temperature', '— °C');
    set('humidity', '— %');
    set('soil', '— %');
    set('voltage', '— V');
    set('updated', 'No current reading');
    set('prediction-status', message);
    set('recommendation', 'Waiting for readings');
}

// Live monitoring

async function update() {

    try {

        const d = await get('/api/readings');

        if (!d.connected) {

            waiting(d.status);

        } else {

            set('status', 'Arduino connected');
            set('temperature', d.temperature + ' °C');
            set('humidity', d.humidity + ' %');
            set('soil', d.soil_moisture + ' %');

            set(
                'voltage',
                Number(d.predicted_voltage).toFixed(3) + ' V'
            );

            set('updated', 'Last updated: ' + d.timestamp);
            set('prediction-status', d.prediction_status);
            set('recommendation', d.recommendation);
        }

        const h = await get('/api/history');

        table(
            'live-table',

            h.length
                ? [...h].reverse().map(r => [
                    r.timestamp,
                    r.temperature,
                    r.humidity,
                    r.soil_moisture,
                    r.predicted_voltage
                ])
                : [['No readings', '—', '—', '—', '—']]
        );

        chart(
            'voltageChart',
            'line',
            h.map(r => r.timestamp),
            h.map(r => r.predicted_voltage),
            'Predicted voltage (V)'
        );

    } catch (error) {

        waiting('Server connection error');
        console.error(error);

    } finally {

        setTimeout(update, 2000);
    }
}

reference();
update();
