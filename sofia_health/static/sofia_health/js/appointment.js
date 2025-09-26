// Appointment Form Handler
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
        this.form.addEventListener('submit', (e) => {
            this.handleSubmit(e);
        });
        
        this.setupDateInput();
        
        const providerSelect = this.form.querySelector('select[name="provider"]');
        const dateInput = this.form.querySelector('input[name="appointment_date"]');
        
        // Time slots are already loaded by Django form, no need for dynamic loading
        
        // Load providers after a short delay to ensure DOM is ready
        setTimeout(() => {
            this.loadProviders();
        }, 100);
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
        if (!providerSelect) {
            console.error('Provider select element not found');
            return;
        }

        // Check if providers are already loaded (Django form should populate them)
        const existingOptions = providerSelect.querySelectorAll('option');
        if (existingOptions.length > 1) { // More than just the default empty option
            return;
        }

        providerSelect.innerHTML = '<option value="">Loading providers...</option>';
        providerSelect.disabled = true;

        try {
            const response = await this.apiService.getProviders();
            
            if (response.success && response.data && Array.isArray(response.data) && response.data.length > 0) {
                providerSelect.innerHTML = '<option value="">Select a provider...</option>';
                
                response.data.forEach(provider => {
                    const option = document.createElement('option');
                    option.value = provider.id;
                    option.textContent = provider.name;
                    providerSelect.appendChild(option);
                });
                providerSelect.disabled = false;
            } else {
                providerSelect.innerHTML = '<option value="">No providers available</option>';
                providerSelect.disabled = false;
            }
        } catch (error) {
            console.error('Error loading providers:', error);
            providerSelect.innerHTML = '<option value="">Error loading providers</option>';
            providerSelect.disabled = false;
        }
    }


    async handleSubmit(e) {
        e.preventDefault();

        if (this.isSubmitting) {
            return;
        }
        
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
                const apiResponse = response.data;
                const appointmentData = apiResponse.data;

                if (!appointmentData || !appointmentData.id) {
                    this.showError('Invalid appointment data received. Please try again.');
                    return;
                }

                try {
                    this.redirectToPayment(appointmentData);
                } catch (error) {
                    this.showError('Failed to redirect to payment page. Please try again.');
                }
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
        `;
        toast.innerHTML = `
            <div style="font-size: 24px;">${type === 'success' ? '✅' : '❌'}</div>
            <div>${message}</div>
        `;
        toastContainer.prepend(toast);

        setTimeout(() => {
            toast.style.transform = 'scale(1) translateY(0)';
            toast.style.opacity = '1';
        }, 10);

        setTimeout(() => {
            toast.style.transform = 'scale(0.8) translateY(-20px)';
            toast.style.opacity = '0';
            toast.addEventListener('transitionend', () => toast.parentNode.removeChild(toast));
        }, 300);
    }

    redirectToPayment(appointmentData) {
        if (!appointmentData || !appointmentData.id) {
            this.showError('Invalid appointment data. Please try again.');
            return;
        }
        
        const paymentUrl = new URL('/payment/', window.location.origin);
        
        paymentUrl.searchParams.set('appointment_id', appointmentData.id);
        paymentUrl.searchParams.set('client_name', appointmentData.client_name || '');
        paymentUrl.searchParams.set('client_email', appointmentData.client_email || '');
        paymentUrl.searchParams.set('client_phone', appointmentData.client_phone || '');
        paymentUrl.searchParams.set('doctor_name', appointmentData.doctor_name || '');
        paymentUrl.searchParams.set('appointment_date', appointmentData.appointment_date || '');
        paymentUrl.searchParams.set('appointment_time', appointmentData.appointment_time || '');
        paymentUrl.searchParams.set('duration_minutes', appointmentData.duration_minutes || '');
        paymentUrl.searchParams.set('location', appointmentData.location || '');
        paymentUrl.searchParams.set('notes', appointmentData.notes || '');
        paymentUrl.searchParams.set('provider', appointmentData.provider_id || '');
        
        try {
            window.location.href = paymentUrl.toString();
        } catch (error) {
            this.showError('Failed to redirect to payment page. Please try again.');
        }
    }
}

// Initialize appointment forms
document.addEventListener('DOMContentLoaded', function() {
    const bookingForms = document.querySelectorAll('.api-booking-form');
    bookingForms.forEach(form => {
        new AppointmentFormHandler(form.id);
    });
    
    const specificForm = document.getElementById('bookAppointmentForm');
    if (specificForm) {
        new AppointmentFormHandler(specificForm.id);
    }
});
