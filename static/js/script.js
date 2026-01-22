// Theme Toggle
const themeToggle = document.getElementById('themeToggle');
if (themeToggle) {
    themeToggle.addEventListener('click', () => {
        document.body.classList.toggle('dark-theme');
        const icon = themeToggle.querySelector('i');
        if (document.body.classList.contains('dark-theme')) {
            icon.classList.remove('fa-moon');
            icon.classList.add('fa-sun');
            localStorage.setItem('theme', 'dark');
        } else {
            icon.classList.remove('fa-sun');
            icon.classList.add('fa-moon');
            localStorage.setItem('theme', 'light');
        }
    });
    
    // Load saved theme
    if (localStorage.getItem('theme') === 'dark') {
        document.body.classList.add('dark-theme');
        const icon = themeToggle.querySelector('i');
        icon.classList.remove('fa-moon');
        icon.classList.add('fa-sun');
    }
}

// Modal Functions
const importModal = document.getElementById('importModal');
const importBtn = document.getElementById('importBtn');
const modalCloses = document.querySelectorAll('.modal-close');

if (importBtn) {
    importBtn.addEventListener('click', (e) => {
        e.preventDefault();
        importModal.classList.add('active');
    });
}

modalCloses.forEach(closeBtn => {
    closeBtn.addEventListener('click', () => {
        importModal.classList.remove('active');
    });
});

// Close modal when clicking outside
importModal.addEventListener('click', (e) => {
    if (e.target === importModal) {
        importModal.classList.remove('active');
    }
});

// Import Form
const importForm = document.getElementById('importForm');
if (importForm) {
    importForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const formData = new FormData(importForm);
        const replaceData = formData.get('replace') === 'on';
        
        try {
            const response = await fetch('/api/stagiaires/import', {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            
            if (result.success) {
                alert('✅ Import réussi! ' + result.count + ' stagiaires importés.');
                importModal.classList.remove('active');
                importForm.reset();
                
                // Reload the page to show new data
                window.location.reload();
            } else {
                throw new Error(result.error);
            }
        } catch (error) {
            alert('❌ Erreur d\'import: ' + error.message);
        }
    });
}

// Alert Close Buttons
document.querySelectorAll('.alert-close').forEach(btn => {
    btn.addEventListener('click', function() {
        this.closest('.alert').remove();
    });
});

// Auto-remove alerts after 5 seconds
setTimeout(() => {
    document.querySelectorAll('.alert').forEach(alert => {
        alert.remove();
    });
}, 5000);

// Database Status Check
async function checkDBStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        
        const statusElement = document.getElementById('dbStatus');
        if (statusElement) {
            const icon = statusElement.querySelector('i');
            if (data.status === 'OK') {
                icon.style.color = '#2ecc71';
                statusElement.title = 'Base de données connectée';
            } else {
                icon.style.color = '#e74c3c';
                statusElement.title = 'Erreur de connexion: ' + data.message;
            }
        }
    } catch (error) {
        console.error('Erreur de vérification DB:', error);
    }
}

// Check DB status on load and every 30 seconds
document.addEventListener('DOMContentLoaded', function() {
    checkDBStatus();
    setInterval(checkDBStatus, 30000);
});

// Utility function to show notification
function showNotification(message, type = 'info') {
    // Remove existing notification
    const existing = document.querySelector('.notification');
    if (existing) existing.remove();
    
    // Create notification
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i>
        <span>${message}</span>
        <button class="notification-close"><i class="fas fa-times"></i></button>
    `;
    
    // Add styles
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'success' ? '#2ecc71' : '#e74c3c'};
        color: white;
        border-radius: 10px;
        display: flex;
        align-items: center;
        gap: 10px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        z-index: 9999;
        animation: slideInRight 0.3s ease;
        max-width: 400px;
    `;
    
    // Close button
    const closeBtn = notification.querySelector('.notification-close');
    closeBtn.addEventListener('click', () => notification.remove());
    
    // Auto remove after 5 seconds
    setTimeout(() => notification.remove(), 5000);
    
    document.body.appendChild(notification);
}

// Dark theme styles
if (document.body.classList.contains('dark-theme')) {
    document.documentElement.style.setProperty('--primary', '#4cc9f0');
    document.documentElement.style.setProperty('--primary-dark', '#3a0ca3');
    document.documentElement.style.setProperty('--light', '#2d3748');
    document.documentElement.style.setProperty('--dark', '#f8f9fa');
    document.documentElement.style.setProperty('--gray-light', '#4a5568');
}

// Export JSON button
document.addEventListener('click', async (e) => {
    if (e.target.closest('a[href*="/api/stagiaires/export"]')) {
        e.preventDefault();
        
        try {
            const response = await fetch('/api/stagiaires/export');
            const result = await response.json();
            
            if (result.success) {
                showNotification('Export réussi! ' + result.count + ' stagiaires exportés.', 'success');
                
                // Download the file
                const downloadResponse = await fetch('/' + result.filename);
                const blob = await downloadResponse.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = result.filename.split('/').pop();
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                window.URL.revokeObjectURL(url);
            } else {
                throw new Error(result.error);
            }
        } catch (error) {
            showNotification('Erreur d\'export: ' + error.message, 'danger');
        }
    }
});

// Handle API errors globally
window.addEventListener('unhandledrejection', function(event) {
    console.error('Unhandled promise rejection:', event.reason);
    showNotification('Une erreur est survenue: ' + event.reason.message, 'danger');
});