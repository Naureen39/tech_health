class AppointmentService {
    constructor() {
        this.baseURL = '/api';
    }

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

    async bookAppointment(appointmentData) {
        return await this.makeRequest('/appointments/book/', {
            method: 'POST',
            body: JSON.stringify(appointmentData)
        });
    }

    async getProviders() {
        return await this.makeRequest('/providers/');
    }


    async createPayment(paymentData) {
        return await this.makeRequest('/payments/create/', {
            method: 'POST',
            body: JSON.stringify(paymentData)
        });
    }

    async createPaymentIntent(paymentData) {
        return await this.makeRequest('/payments/create-intent/', {
            method: 'POST',
            body: JSON.stringify(paymentData)
        });
    }

    /**
     * Get payment status
     */
    async getPaymentStatus(paymentId) {
        return await this.makeRequest(`/payments/${paymentId}/status/`);
    }

    /**
     * Confirm a payment
     */
    async confirmPayment(paymentData) {
        return await this.makeRequest('/payments/confirm/', {
            method: 'POST',
            body: JSON.stringify(paymentData)
        });
    }

    /**
     * Create a refund
     */
    async createRefund(refundData) {
        return await this.makeRequest('/payments/refund/', {
            method: 'POST',
            body: JSON.stringify(refundData)
        });
    }

    /**
     * Get payment configuration
     */
    async getPaymentConfig() {
        return await this.makeRequest('/payments/config/');
    }
}

window.AppointmentService = AppointmentService;
