class BookingFormValidator {
    constructor(formId) {
        this.form = document.getElementById(formId);
        if (!this.form) return;
        
        this.submitBtn = this.form.querySelector('#submitBtn');
        this.btnText = this.submitBtn?.querySelector('.btn-text');
        
        this.initializeElements();
        this.setupValidation();
        this.bindEvents();
    }
    
    initializeElements() {
        this.dateInput = this.form.querySelector('input[type="date"]');
        this.timeSelect = this.form.querySelector('select[name*="appointment_time"]');
        this.emailInput = this.form.querySelector('input[type="email"]');
        this.phoneInput = this.form.querySelector('input[type="tel"], input[name*="phone"]');
        this.durationInput = this.form.querySelector('input[type="number"][name*="duration"]');
        this.nameInput = this.form.querySelector('input[name*="name"]');
        this.providerSelect = this.form.querySelector('select[name*="provider"]');
    }
    
    setupValidation() {
=        if (this.dateInput) {
            const today = new Date().toISOString().split('T')[0];
            this.dateInput.setAttribute('min', today);
        }
    }
    
    bindEvents() {
        if (this.dateInput) this.dateInput.addEventListener('blur', () => this.validateDate());
        if (this.timeSelect) this.timeSelect.addEventListener('change', () => this.validateTimeSlot());
        if (this.emailInput) this.emailInput.addEventListener('blur', () => this.validateEmail());
        if (this.phoneInput) this.phoneInput.addEventListener('blur', () => this.validatePhone());
        if (this.durationInput) this.durationInput.addEventListener('blur', () => this.validateDuration());
        
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
    }
    
    validateDate() {
        if (!this.dateInput) return true;
        
        const selectedDate = new Date(this.dateInput.value);
        const today = new Date();
        today.setHours(0, 0, 0, 0);
        
        if (selectedDate < today) {
            this.showFieldError(this.dateInput, 'Date cannot be in the past');
            return false;
        }
        this.clearFieldError(this.dateInput);
        return true;
    }
    
    validateTimeSlot() {
        if (!this.timeSelect) return true;
        
        const selectedValue = this.timeSelect.value;
        
        if (!selectedValue) {
            this.showFieldError(this.timeSelect, 'Please select a time');
            return false;
        }
        
=        if (this.dateInput && this.dateInput.value) {
            const selectedDate = new Date(this.dateInput.value);
            const selectedTime = selectedValue.split(':');
            const selectedDateTime = new Date(selectedDate);
            selectedDateTime.setHours(parseInt(selectedTime[0]), parseInt(selectedTime[1]), 0, 0);
            
            const now = new Date();
            if (selectedDateTime <= now) {
                this.showFieldError(this.timeSelect, 'Selected time is in the past');
                return false;
            }
        }
        
        this.clearFieldError(this.timeSelect);
        return true;
    }
    
    validateEmail() {
        if (!this.emailInput) return true;
        
        const email = this.emailInput.value.trim();
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        
        if (email && !emailRegex.test(email)) {
            this.showFieldError(this.emailInput, 'Please enter a valid email address');
            return false;
        }
        this.clearFieldError(this.emailInput);
        return true;
    }
    
    validatePhone() {
        if (!this.phoneInput) return true;
        
        const phone = this.phoneInput.value.trim();
        const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
        
        if (phone && !phoneRegex.test(phone.replace(/[\s\-\(\)]/g, ''))) {
            this.showFieldError(this.phoneInput, 'Please enter a valid phone number');
            return false;
        }
        this.clearFieldError(this.phoneInput);
        return true;
    }
    
    validateDuration() {
        if (!this.durationInput) return true;
        
        const duration = parseInt(this.durationInput.value);
        
=        if (!duration || duration === 0) {
            this.durationInput.value = 30;
            this.clearFieldError(this.durationInput);
            return true;
        }
        
        if (duration < 15 || duration > 240) {
            this.showFieldError(this.durationInput, 'Duration must be between 15 and 240 minutes');
            return false;
        }
        this.clearFieldError(this.durationInput);
        return true;
    }
    
    validateRequired() {
        let isValid = true;
        
        const requiredFields = [
            { input: this.nameInput, message: 'Full name is required' },
            { input: this.emailInput, message: 'Email is required' },
            { input: this.providerSelect, message: 'Please select a provider' },
            { input: this.dateInput, message: 'Date is required' },
            { input: this.timeSelect, message: 'Please select a time' }
        ];
        
        requiredFields.forEach(field => {
            if (!field.input || !field.input.value.trim()) {
                this.showFieldError(field.input, field.message);
                isValid = false;
            } else {
                this.clearFieldError(field.input);
            }
        });
        
        return isValid;
    }
    
    showFieldError(input, message) {
        if (!input) return;
        
        this.clearFieldError(input);
        const errorDiv = document.createElement('div');
        errorDiv.className = 'text-danger field-error';
        errorDiv.textContent = message;
        input.parentNode.appendChild(errorDiv);
        input.classList.add('is-invalid');
    }
    
    clearFieldError(input) {
        if (!input) return;
        
        const existingError = input.parentNode.querySelector('.field-error');
        if (existingError) {
            existingError.remove();
        }
        input.classList.remove('is-invalid');
    }
    
    validateForm() {
        const isDateValid = this.validateDate();
        const isTimeSlotValid = this.validateTimeSlot();
        const isEmailValid = this.validateEmail();
        const isPhoneValid = this.validatePhone();
        const isDurationValid = this.validateDuration();
        const isRequiredValid = this.validateRequired();
        
        return isDateValid && isTimeSlotValid && isEmailValid && isPhoneValid && isDurationValid && isRequiredValid;
    }
    
    handleSubmit(e) {
        e.preventDefault();
        
        if (this.validateForm()) {
            this.submitBtn.classList.add('loading');
            this.btnText.textContent = 'Processing...';
            this.submitBtn.disabled = true;
            
            this.form.submit();
        } else {
            const firstError = this.form.querySelector('.is-invalid');
            if (firstError) {
                firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
                firstError.focus();
            }
        }
    }
}

document.addEventListener('DOMContentLoaded', function() {
    const bookingForms = document.querySelectorAll('.booking-form');
    bookingForms.forEach(form => {
        const formId = form.querySelector('form')?.id;
        if (formId) {
            new BookingFormValidator(formId);
        }
    });
});
