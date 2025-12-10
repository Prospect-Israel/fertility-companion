// Main JavaScript for fertility app

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize date pickers
    initializeDatePickers();
    
    // Handle form submissions
    initializeForms();
    
    // Initialize calendar if present
    initializeCalendar();
});

function initializeTooltips() {
    // Add tooltip functionality to elements with data-tooltip
    const tooltipElements = document.querySelectorAll('[data-tooltip]');
    tooltipElements.forEach(element => {
        element.addEventListener('mouseenter', showTooltip);
        element.addEventListener('mouseleave', hideTooltip);
    });
}

function showTooltip(event) {
    const tooltipText = event.target.getAttribute('data-tooltip');
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip';
    tooltip.textContent = tooltipText;
    tooltip.style.position = 'absolute';
    tooltip.style.background = 'rgba(0,0,0,0.8)';
    tooltip.style.color = 'white';
    tooltip.style.padding = '5px 10px';
    tooltip.style.borderRadius = '4px';
    tooltip.style.zIndex = '1000';
    
    document.body.appendChild(tooltip);
    
    const rect = event.target.getBoundingClientRect();
    tooltip.style.left = rect.left + 'px';
    tooltip.style.top = (rect.top - tooltip.offsetHeight - 5) + 'px';
    
    event.target._tooltip = tooltip;
}

function hideTooltip(event) {
    if (event.target._tooltip) {
        event.target._tooltip.remove();
    }
}

function initializeDatePickers() {
    // Set today's date as default for date inputs
    const dateInputs = document.querySelectorAll('input[type="date"]');
    const today = new Date().toISOString().split('T')[0];
    
    dateInputs.forEach(input => {
        if (!input.value) {
            input.value = today;
        }
    });
}

function initializeForms() {
    // Handle period recording form
    const periodForm = document.getElementById('period-form');
    if (periodForm) {
        periodForm.addEventListener('submit', handlePeriodSubmit);
    }
    
    // Handle symptoms form
    const symptomsForm = document.getElementById('symptoms-form');
    if (symptomsForm) {
        symptomsForm.addEventListener('submit', handleSymptomsSubmit);
    }
}

async function handlePeriodSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = {
        start_date: formData.get('start_date'),
        end_date: formData.get('end_date'),
        flow_level: formData.get('flow_level'),
        symptoms: Array.from(formData.getAll('symptoms'))
    };
    
    try {
        const response = await fetch('/record-period', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('Period recorded successfully!', 'success');
            setTimeout(() => {
                window.location.href = '/dashboard';
            }, 1500);
        } else {
            showNotification('Error recording period: ' + result.error, 'error');
        }
    } catch (error) {
        showNotification('Network error. Please try again.', 'error');
    }
}

async function handleSymptomsSubmit(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const data = {
        basal_temp: formData.get('basal_temp'),
        cervical_mucus: formData.get('cervical_mucus'),
        mood_level: formData.get('mood_level'),
        energy_level: formData.get('energy_level'),
        symptoms: Array.from(formData.getAll('symptoms')),
        notes: formData.get('notes')
    };
    
    try {
        const response = await fetch('/record-symptoms', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('Symptoms recorded successfully!', 'success');
            event.target.reset();
        } else {
            showNotification('Error recording symptoms: ' + result.error, 'error');
        }
    } catch (error) {
        showNotification('Network error. Please try again.', 'error');
    }
}

function showNotification(message, type) {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `flash-message flash-${type}`;
    notification.style.position = 'fixed';
    notification.style.top = '100px';
    notification.style.right = '20px';
    notification.style.zIndex = '1000';
    notification.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check' : 'exclamation'}-circle"></i>
        ${message}
    `;
    
    document.body.appendChild(notification);
    
    // Remove notification after 3 seconds
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

function initializeCalendar() {
    // Simple calendar initialization
    const calendar = document.getElementById('fertility-calendar');
    if (calendar) {
        generateCalendar();
    }
}

function generateCalendar() {
    // This would generate a fertility calendar
    // Implementation depends on specific requirements
    console.log('Calendar generation would go here');
}

// Utility function to format dates
function formatDate(date) {
    return new Date(date).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

// Add smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        document.querySelector(this.getAttribute('href')).scrollIntoView({
            behavior: 'smooth'
        });
    });
});