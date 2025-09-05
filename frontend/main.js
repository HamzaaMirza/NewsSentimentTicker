const API_URL = 'http://127.0.0.1:5000/api/sentiment';
const tickerContainer = document.getElementById('ticker-container');

// A helper function to map sentiment score to a color
function getSentimentColor(sentiment) {
    if (sentiment > 1.5) return 'var(--color-positive)';
    if (sentiment < -1.5) return 'var(--color-negative)';
    return 'var(--color-neutral)';
}

async function fetchAndDisplayHeadlines() {
    try {
        const response = await fetch(API_URL);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        
        const events = await response.json();
        tickerContainer.innerHTML = ''; // Clear old headlines

        events.forEach(event => {
            const headlineEl = document.createElement('div');
            headlineEl.classList.add('headline');
            headlineEl.textContent = event.headline;
            headlineEl.style.color = getSentimentColor(event.sentiment);
            
            // Randomly position vertically
            headlineEl.style.top = `${Math.random() * 90}%`;

            tickerContainer.appendChild(headlineEl);

            // --- NEW: Animation Logic ---

            // Get the width of the container and the headline
            const containerWidth = tickerContainer.offsetWidth;
            const headlineWidth = headlineEl.offsetWidth;

            // Define the animation keyframes
            const keyframes = [
                { transform: `translateX(${containerWidth}px)` }, // Start off-screen right
                { transform: `translateX(-${headlineWidth}px)` }  // End off-screen left
            ];

            // Define the animation timing and properties
            const timing = {
                // Duration is based on width to create a consistent scroll speed
                duration: (containerWidth + headlineWidth) * 15, // Adjust '15' to change speed
                iterations: Infinity, // Loop forever
                // Add a random delay so they don't all start at once
                delay: Math.random() * 5000 
            };

            // Apply the animation
            headlineEl.animate(keyframes, timing);
        });

    } catch (error) {
        console.error("Could not fetch headlines:", error);
        tickerContainer.textContent = "Error loading headlines. Is the backend server running?";
    }
}

// Initial fetch
fetchAndDisplayHeadlines();