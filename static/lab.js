
(() => {

    const temp = document.getElementById('lab-temp');
    const humidity = document.getElementById('lab-humidity');
    const soil = document.getElementById('lab-soil');

    const form = document.getElementById('lab-form');
    const button = document.getElementById('lab-predict');

    const voltage = document.getElementById('lab-voltage');
    const status = document.getElementById('lab-status');
    const previous = document.getElementById('lab-previous');

    const details = document.getElementById('lab-run-values');

    const presets = document.querySelectorAll('.lab-presets button');

    let lastPrediction = null;

    function updateLabels() {

        document.getElementById('lab-temp-value').textContent =
            temp.value + '°C';

        document.getElementById('lab-humidity-value').textContent =
            humidity.value + '%';

        document.getElementById('lab-soil-value').textContent =
            soil.value + '%';
    }

    function conditionsChanged() {

        updateLabels();

        voltage.textContent = '— V';

        status.textContent =
            'Conditions changed. Select Predict voltage.';

        details.textContent =
            'Waiting for a new prediction.';

        if (lastPrediction !== null) {
            previous.textContent =
                'Previous prediction: ' +
                lastPrediction.toFixed(3) + ' V';
        }
    }

    temp.addEventListener('input', conditionsChanged);
    humidity.addEventListener('input', conditionsChanged);
    soil.addEventListener('input', conditionsChanged);

    presets.forEach(preset => {

        preset.addEventListener('click', () => {

            temp.value = preset.dataset.temp;
            humidity.value = preset.dataset.humidity;
            soil.value = preset.dataset.soil;

            conditionsChanged();
        });
    });

    form.addEventListener('submit', async event => {

        event.preventDefault();

        const readings = {
            temperature: Number(temp.value),
            humidity: Number(humidity.value),
            soil_moisture: Number(soil.value)
        };

        const controls = [temp, humidity, soil, ...presets, button];

        controls.forEach(control => control.disabled = true);

        button.textContent = 'Predicting...';
        status.textContent = 'Random Forest is analyzing conditions...';

        try {

            const response = await fetch('/api/simulate', {

                method: 'POST',

                headers: {
                    'Content-Type': 'application/json'
                },

                body: JSON.stringify(readings)
            });

            const result = await response.json();

            if (!response.ok) {
                throw Error(result.error || 'Prediction failed');
            }

            const predicted = Number(result.predicted_voltage);

            if (!Number.isFinite(predicted)) {
                throw Error('Invalid prediction');
            }

            voltage.textContent = predicted.toFixed(3) + ' V';

            status.textContent = result.prediction_status;

            details.textContent =
                readings.temperature + '°C · ' +
                readings.humidity + '% humidity · ' +
                readings.soil_moisture + '% soil moisture';

            if (lastPrediction !== null) {

                const difference = predicted - lastPrediction;

                previous.textContent =
                    'Previous prediction: ' +
                    lastPrediction.toFixed(3) +
                    ' V · Change: ' +
                    (difference >= 0 ? '+' : '') +
                    difference.toFixed(3) + ' V';

            } else {

                previous.textContent = 'First prediction completed.';
            }

            lastPrediction = predicted;

        } catch (error) {

            voltage.textContent = '— V';
            status.textContent = 'Prediction failed. Please try again.';
            details.textContent = 'No result for this scenario.';

            console.error(error);

        } finally {

            controls.forEach(control => control.disabled = false);

            button.textContent = 'Predict voltage';
        }
    });

    updateLabels();

})();
