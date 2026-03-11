// AgriLink 360 - Frontend Interactivity

document.addEventListener('DOMContentLoaded', () => {
    
    // 1. Crop Advisor Form Logic
    const advisorForm = document.getElementById('advisor-form');
    if (advisorForm) {
        advisorForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const formData = {
                soil_type: document.getElementById('soil_type').value,
                N: document.getElementById('N').value,
                P: document.getElementById('P').value,
                K: document.getElementById('K').value,
                ph: document.getElementById('ph').value,
                temperature: document.getElementById('temperature').value,
                humidity: document.getElementById('humidity').value,
                rainfall: document.getElementById('rainfall').value,
                area: document.getElementById('area').value,
                month: document.getElementById('month').value,
                climate: window.detectedClimate || "Unknown"
            };

            try {
                const response = await fetch('http://localhost:5000/api/predict_crop', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(formData)
                });
                
                const data = await response.json();
                
                if (data.error) {
                    alert(data.error);
                } else {
                    displayResult(data);
                }
            } catch (err) {
                console.error("Prediction Error:", err);
                alert("Make sure the backend is running at http://localhost:5000");
            }
        });
    }

    // 1b. Location and Weather Auto-Fetch Logic
    const locBtn = document.getElementById('enable-location-btn');
    const locStatus = document.getElementById('loc-status');
    const tempInput = document.getElementById('temperature');
    const humInput = document.getElementById('humidity');
    const rainInput = document.getElementById('rainfall');
    const climateDisplay = document.getElementById('detected-climate');
    
    if (locBtn) {
        locBtn.addEventListener('click', () => {
            if (!navigator.geolocation) {
                alert('Geolocation is not supported by your browser.');
                return;
            }
            
            locStatus.innerText = "Locating...";
            locBtn.disabled = true;

            navigator.geolocation.getCurrentPosition(async (position) => {
                const lat = position.coords.latitude;
                const lon = position.coords.longitude;
                document.getElementById('lat').value = lat;
                document.getElementById('lon').value = lon;
                
                locStatus.innerText = "Fetching weather...";

                try {
                    const response = await fetch(`http://localhost:5000/api/weather_by_loc?lat=${lat}&lon=${lon}`);
                    const data = await response.json();
                    
                    if (data.error) throw new Error(data.error);

                    tempInput.value = data.temperature;
                    humInput.value = data.humidity;
                    rainInput.value = data.rainfall; // Extracted or mocked from weather API

                    // Disable inputs since auto-weather is enabled
                    tempInput.readOnly = true;
                    humInput.readOnly = true;
                    rainInput.readOnly = true;

                    // Compute Climate Category
                    let climate = "Normal";
                    if (data.humidity > 70 && data.rainfall > 80) climate = "Humid";
                    else if (data.rainfall > 120) climate = "Rainy";
                    else if (data.humidity < 40) climate = "Dry";
                    
                    window.detectedClimate = climate;
                    climateDisplay.innerText = `Detected Climate: ${climate}`;
                    locStatus.innerText = "Weather auto-filled!";
                    
                } catch (err) {
                    console.error(err);
                    locStatus.innerText = "Failed to fetch weather.";
                    locBtn.disabled = false;
                }
            }, (error) => {
                alert('Unable to retrieve your location.');
                locStatus.innerText = "";
                locBtn.disabled = false;
            });
        });
    }

    // 2. Disease Checker Logic
    const diseaseBtn = document.getElementById('check-disease');
    if (diseaseBtn) {
        diseaseBtn.addEventListener('click', async () => {
            const symptoms = document.getElementById('symptom-select').value;
            if (!symptoms) return alert("Please select a symptom");

            try {
                const response = await fetch('http://localhost:5000/api/disease', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ symptoms })
                });
                
                const data = await response.json();
                
                const resultBox = document.getElementById('disease-result');
                document.getElementById('disease-name').innerText = data.disease;
                document.getElementById('treatment-info').innerText = data.treatment;
                resultBox.style.display = 'block';
            } catch (err) {
                console.error("Disease API Error:", err);
            }
        });
    }
});

function displayResult(data) {
    const resultBox = document.getElementById('prediction-result');
    resultBox.style.display = 'block';
    
    document.getElementById('rec-crop').innerText = `Recommended Crop: ${data.recommended_crop}`;
    document.getElementById('rec-reason').innerHTML = `<strong>Reason:</strong> ${data.reason}`;
    document.getElementById('yield-est').innerText = data.yield_estimation;
    document.getElementById('price-sug').innerText = data.price_suggestion;
    document.getElementById('manure-info').innerText = `${data.manure_amount} (${data.manure_interval})`;
    document.getElementById('ph-tip').innerText = data.ph_suggestion;
    
    const list = document.getElementById('sustainability-list');
    list.innerHTML = data.sustainability_tips.map(tip => `<li>${tip}</li>`).join('');
    
    // Smooth scroll to result
    resultBox.scrollIntoView({ behavior: 'smooth' });
}
