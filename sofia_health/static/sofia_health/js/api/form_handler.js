/**
 * Form Handler - Single Responsibility: Handle form interactions and API calls
 */
class AppointmentFormHandler {
    constructor(formId) {
        this.form = document.getElementById(formId);
        this.apiService = new AppointmentService();
        this.isSubmitting = false;
        
        if (this.form) {
            this.initializeForm();
        }
    }

    initializeForm() {
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        this.setupDateInput();
        this.loadProviders();
        
        const providerSelect = this.form.querySelector('select[name="provider"]');
        const dateInput = this.form.querySelector('input[name="appointment_date"]');
        
        if (providerSelect) {
            providerSelect.addEventListener('change', () => this.loadTimeSlots());
        }
        
        if (dateInput) {
            dateInput.addEventListener('change', () => this.loadTimeSlots());
        }
    }

    setupDateInput() {
        const dateInput = this.form.querySelector('input[name="appointment_date"]');
        if (dateInput) {
            const tomorrow = new Date();
            tomorrow.setDate(tomorrow.getDate() + 1);
            const tomorrowString = tomorrow.toISOString().split('T')[0];
            dateInput.setAttribute('min', tomorrowString);
            dateInput.value = tomorrowString;
        }
    }

    async loadProviders() {
        const providerSelect = this.form.querySelector('select[name="provider"]');
        if (!providerSelect) return;

        const response = await this.apiService.getProviders();
        
        if (response.success) {
            providerSelect.innerHTML = '';
            
            const defaultOption = document.createElement('option');
            defaultOption.value = '';
            defaultOption.textContent = 'Select a provider...';
            providerSelect.appendChild(defaultOption);
            
            response.data.data.forEach((provider, index) => {
                const option = document.createElement('option');
                option.value = provider.id;
                option.textContent = `${provider.name} - ${provider.specialty}`;
                providerSelect.appendChild(option);
            });
            
            if (response.data.data.length > 0) {
                providerSelect.value = response.data.data[0].id;
            }
            
            this.loadTimeSlots();
        } else {
            this.showError('Failed to load providers. Please refresh the page.');
        }
    }

    async loadTimeSlots() {
        const providerSelect = this.form.querySelector('select[name="provider"]');
        const dateInput = this.form.querySelector('input[name="appointment_date"]');
        const timeSelect = this.form.querySelector('select[name="appointment_time"]');
        
        if (!providerSelect || !dateInput || !timeSelect) return;
        
        const providerId = providerSelect.value;
        const date = dateInput.value;
        
        if (!providerId || !date) {
            timeSelect.innerHTML = '<option value="">Select a time...</option>';
            return;
        }

        timeSelect.innerHTML = '<option value="">Loading time slots...</option>';
        timeSelect.disabled = true;

        const response = await this.apiService.getTimeSlots(providerId, date);
        
        if (response.success) {
            timeSelect.innerHTML = '<option value="">Select a time...</option>';
            
            response.data.data.available_slots.forEach(slot => {
                const option = document.createElement('option');
                option.value = slot.time;
                option.textContent = slot.display;
                timeSelect.appendChild(option);
            });
            
            timeSelect.disabled = false;
        } else {
            timeSelect.innerHTML = '<option value="">No available slots</option>';
            timeSelect.disabled = false;
            this.showError(response.error || 'Failed to load time slots.');
        }
    }

    async handleSubmit(e) {
        e.preventDefault();
        
        if (this.isSubmitting) return;
        
        this.isSubmitting = true;
        this.showLoading(true);
        
        try {
            const formData = new FormData(this.form);
            const appointmentData = {};
            
            for (const [key, value] of formData.entries()) {
                appointmentData[key] = value;
            }
            
            if (appointmentData.duration_minutes) {
                appointmentData.duration_minutes = parseInt(appointmentData.duration_minutes);
            }
            
            if (appointmentData.provider) {
                appointmentData.provider_id = parseInt(appointmentData.provider);
            }
            
            const response = await this.apiService.bookAppointment(appointmentData);
            
            if (response.success) {
                const appointmentData = response.data.data;
                const doctorName = appointmentData.doctor_name;
                const appointmentDate = appointmentData.appointment_date;
                const appointmentTime = appointmentData.appointment_time;
                
                const successMessage = `Your appointment with ${doctorName} is confirmed for ${appointmentDate} at ${appointmentTime}`;
                this.showSuccess(successMessage);
                this.form.reset();
                this.loadProviders();
            } else {
                this.showError(response.error || 'Failed to book appointment.');
            }
            
        } catch (error) {
            this.showError('An unexpected error occurred. Please try again.');
        } finally {
            this.isSubmitting = false;
            this.showLoading(false);
        }
    }

    showLoading(show) {
        const submitButton = this.form.querySelector('button[type="submit"]');
        if (submitButton) {
            submitButton.disabled = show;
            submitButton.textContent = show ? 'Booking...' : 'Book Appointment';
        }
    }

    showSuccess(message) {
        this.showToast(message, 'success');
    }

    showError(message) {
        this.showToast(message, 'error');
    }

    showToast(message, type = 'success') {
        let toastContainer = document.getElementById('toast-container');
        if (!toastContainer) {
            toastContainer = document.createElement('div');
            toastContainer.id = 'toast-container';
            toastContainer.style.cssText = `
                position: fixed;
                top: 50%;
                left: 50%;
                transform: translate(-50%, -50%);
                z-index: 9999;
                max-width: 500px;
                width: 90%;
            `;
            document.body.appendChild(toastContainer);
        }

        const toast = document.createElement('div');
        toast.className = `toast-notification toast-${type}`;
        toast.style.cssText = `
            background: ${type === 'success' ? '#d4edda' : '#f8d7da'};
            color: ${type === 'success' ? '#155724' : '#721c24'};
            border: 1px solid ${type === 'success' ? '#c3e6cb' : '#f5c6cb'};
            border-radius: 12px;
            padding: 24px 32px;
            margin-bottom: 10px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
            display: flex;
            align-items: center;
            gap: 16px;
            transform: scale(0.8) translateY(-20px);
            opacity: 0;
            transition: all 0.3s ease-in-out;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            font-size: 16px;
            font-weight: 500;
            text-align: center;
            backdrop-filter: blur(10px);
        `;

        const icon = document.createElement('div');
        icon.innerHTML = type === 'success' ? '✅' : '❌';
        icon.style.cssText = 'font-size: 18px; flex-shrink: 0;';
        toast.appendChild(icon);

        const messageDiv = document.createElement('div');
        messageDiv.textContent = message;
        messageDiv.style.cssText = 'flex: 1; line-height: 1.4;';
        toast.appendChild(messageDiv);

        const closeBtn = document.createElement('button');
        closeBtn.innerHTML = '×';
        closeBtn.style.cssText = `
            background: none;
            border: none;
            font-size: 20px;
            font-weight: bold;
            color: inherit;
            cursor: pointer;
            padding: 0;
            margin-left: 8px;
            opacity: 0.7;
            transition: opacity 0.2s;
        `;
        closeBtn.onmouseover = () => closeBtn.style.opacity = '1';
        closeBtn.onmouseout = () => closeBtn.style.opacity = '0.7';
        closeBtn.onclick = () => this.hideToast(toast);
        toast.appendChild(closeBtn);

        toastContainer.appendChild(toast);

        setTimeout(() => {
            toast.style.transform = 'scale(1) translateY(0)';
            toast.style.opacity = '1';
        }, 10);

        setTimeout(() => {
            this.hideToast(toast);
        }, 5000);
    }

    hideToast(toast) {
        toast.style.transform = 'scale(0.8) translateY(-20px)';
        toast.style.opacity = '0';
        setTimeout(() => {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 300);
    }
}

document.addEventListener('DOMContentLoaded', function() {
    console.log('Form handler script loaded');
    const bookingForms = document.querySelectorAll('.api-booking-form');
    console.log('Found forms:', bookingForms.length);
    bookingForms.forEach(form => {
        console.log('Initializing form:', form.id);
        new AppointmentFormHandler(form.id);
    });
});
