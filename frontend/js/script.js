// AgriLink 360 - Frontend Interactivity

document.addEventListener('DOMContentLoaded', () => {
    
    // 1. Crop Advisor Form Logic
    const advisorForm = document.getElementById('advisor-form');
    if (advisorForm) {
        advisorForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const formData = {
                N: document.getElementById('N').value,
                P: document.getElementById('P').value,
                K: document.getElementById('K').value,
                ph: document.getElementById('ph').value,
                temperature: document.getElementById('temperature').value,
                humidity: document.getElementById('humidity').value,
                rainfall: document.getElementById('rainfall').value
            };

            try {
                const response = await fetch('http://localhost:5000/api/predict', {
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
    document.getElementById('yield-est').innerText = data.yield_estimation;
    document.getElementById('price-sug').innerText = data.price_suggestion;
    document.getElementById('manure-info').innerText = `${data.manure_amount} (${data.manure_interval})`;
    document.getElementById('ph-tip').innerText = data.ph_suggestion;
    
    const list = document.getElementById('sustainability-list');
    list.innerHTML = data.sustainability_tips.map(tip => `<li>${tip}</li>`).join('');
    
    // Smooth scroll to result
    resultBox.scrollIntoView({ behavior: 'smooth' });
}
