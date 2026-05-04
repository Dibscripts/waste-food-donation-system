/**
 * app.js - SaveBite frontend JavaScript
 */

/**
 * Get a cookie value by name (used to retrieve CSRF token).
 * @param {string} name - Cookie name
 * @returns {string|null} Cookie value
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

/**
 * Fetch surplus prediction from the API and update the forecast card.
 */
async function fetchSurplusPrediction() {
    const forecastEl = document.getElementById('forecast');
    if (!forecastEl) return;

    const csrfToken = getCookie('csrftoken');

    try {
        const response = await fetch('/api/predict-surplus/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken,
            },
            body: JSON.stringify({ category: 'Cooked Food' }),
        });

        const result = await response.json();

        const kgEl = document.getElementById('forecast-kg');
        const confEl = document.getElementById('forecast-conf');

        if (result.success && kgEl && confEl) {
            kgEl.textContent = result.data.predicted_kg + ' kg';
            confEl.textContent = result.data.confidence;

            // Colour code confidence
            const confColors = { high: '#198754', medium: '#fd7e14', low: '#dc3545' };
            confEl.style.color = confColors[result.data.confidence] || '#333';
        } else {
            if (kgEl) kgEl.textContent = 'Unavailable';
            if (confEl) confEl.textContent = '—';
        }
    } catch (err) {
        const kgEl = document.getElementById('forecast-kg');
        if (kgEl) kgEl.textContent = 'Unavailable';
        console.error('Surplus prediction error:', err);
    }
}

/**
 * Auto-expire: scan all badge-pending elements; if their data-expiry is in the past,
 * add the badge-expired class.
 */
function checkExpiredBadges() {
    const badges = document.querySelectorAll('.badge-pending');
    const now = new Date();
    badges.forEach(badge => {
        const expiry = badge.getAttribute('data-expiry');
        if (expiry) {
            const expiryDate = new Date(expiry);
            if (expiryDate < now) {
                badge.classList.remove('badge-pending');
                badge.classList.add('badge-expired');
                badge.textContent = 'Expired';
            }
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    // Fetch ML surplus prediction if the forecast card exists
    if (document.getElementById('forecast')) {
        fetchSurplusPrediction();
    }

    // Auto-expire pending badges
    checkExpiredBadges();
});
