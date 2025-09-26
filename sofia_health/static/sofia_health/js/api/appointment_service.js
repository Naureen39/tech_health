/**
 * Appointment Service - Single Responsibility: Handle all appointment-related API calls
 */
class AppointmentService {
    constructor() {
        this.baseURL = '/api';
    }

    /**
     * Make HTTP request with error handling
     */
    async makeRequest(endpoint, options = {}) {
        try {
            const response = await fetch(`${this.baseURL}${endpoint}`, {
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': this.getCSRFToken(),
                    ...options.headers
                },
                ...options
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.message || `HTTP error! status: ${response.status}`);
            }

            return {
                success: true,
                data: data,
                status: response.status
            };
        } catch (error) {
            console.error('API Request failed:', error);
            return {
                success: false,
                error: error.message,
                status: error.status || 500
            };
        }
    }

    /**
     * Get CSRF token from cookies
     */
    getCSRFToken() {
        const name = 'csrftoken';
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
     * Book an appointment
     */
    async bookAppointment(appointmentData) {
        return await this.makeRequest('/appointments/book/', {
            method: 'POST',
            body: JSON.stringify(appointmentData)
        });
    }

    /**
     * Get available providers
     */
    async getProviders() {
        return await this.makeRequest('/providers/');
    }

    /**
     * Get available time slots for a provider on a specific date
     */
    async getTimeSlots(providerId, date) {
        return await this.makeRequest(`/time-slots/?provider_id=${providerId}&date=${date}`);
    }
}

window.AppointmentService = AppointmentService;
