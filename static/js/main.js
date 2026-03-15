/**
 * Team Portfolio - Public Frontend Interactivity
 */

// Project tag filter
document.addEventListener('DOMContentLoaded', function() {
    const filterBar = document.getElementById('filterBar');
    const teamGrid = document.getElementById('teamGrid');
    if (!filterBar || !teamGrid) return;

    filterBar.addEventListener('click', function(e) {
        const btn = e.target.closest('.filter-btn');
        if (!btn) return;
        filterBar.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const tag = btn.dataset.tag;
        filterMembers(tag);
    });

    function filterMembers(tag) {
        const cards = teamGrid.querySelectorAll('.member-card');
        cards.forEach(card => {
            const tags = (card.dataset.tags || '').toLowerCase().split(',').map(t => t.trim());
            const show = tag === 'all' || tags.includes(tag.toLowerCase());
            card.style.display = show ? '' : 'none';
        });
    }
});

// Contact form
const contactForm = document.getElementById('contactForm');
if (contactForm) {
    contactForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        const btn = this.querySelector('button[type="submit"]');
        const successMsg = document.getElementById('successMsg');
        const errorMsg = document.getElementById('errorMsg');
        successMsg.style.display = 'none';
        errorMsg.style.display = 'none';

        btn.disabled = true;
        const formData = new FormData(this);
        const data = Object.fromEntries(formData);

        try {
            const res = await fetch('/api/contact', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
            const json = await res.json();
            if (json.success) {
                successMsg.style.display = 'block';
                contactForm.reset();
            } else {
                errorMsg.textContent = json.error || 'Something went wrong';
                errorMsg.style.display = 'block';
            }
        } catch (err) {
            errorMsg.textContent = 'Network error. Please try again.';
            errorMsg.style.display = 'block';
        }
        btn.disabled = false;
    });
}
