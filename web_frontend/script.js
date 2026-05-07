document.addEventListener('DOMContentLoaded', () => {
    const modeBtns = document.querySelectorAll('.mode-btn');
    const inputField = document.getElementById('userInput');
    const generateBtn = document.getElementById('generateBtn');
    const resultsContainer = document.getElementById('results');
    const loadingDiv = document.getElementById('loading');

    let selectedMode = 'Anxiety';

    modeBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            modeBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            selectedMode = btn.getAttribute('data-mode');
        });
    });

    generateBtn.addEventListener('click', async () => {
        const inputText = inputField.value.trim();
        if (!inputText) {
            alert('Please enter a situation to overthink!');
            return;
        }

        // Show loading
        resultsContainer.innerHTML = '';
        loadingDiv.classList.remove('hidden');
        generateBtn.disabled = true;
        generateBtn.style.opacity = '0.7';

        try {
            const response = await fetch('http://127.0.0.1:5000/api/overthink', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    input_text: inputText,
                    mode: selectedMode
                })
            });

            if (!response.ok) throw new Error('API Error');

            const data = await response.json();
            
            // Hide loading
            loadingDiv.classList.add('hidden');
            
            // Render lines with staggered animation
            data.lines.forEach((line, index) => {
                const lineDiv = document.createElement('div');
                lineDiv.className = 'thought-line';
                lineDiv.innerHTML = `<strong>💭</strong> <span>${line}</span>`;
                lineDiv.style.animationDelay = `${index * 0.4}s`; // Stagger effect
                resultsContainer.appendChild(lineDiv);
            });

        } catch (error) {
            alert('Error connecting to the backend. Is the Flask server running?');
            loadingDiv.classList.add('hidden');
        } finally {
            generateBtn.disabled = false;
            generateBtn.style.opacity = '1';
        }
    });
});
