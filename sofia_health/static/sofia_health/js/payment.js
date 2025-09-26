// Payment Handler
class PaymentHandler {
    constructor(formId, options = {}) {
        this.form = document.getElementById(formId);
        this.stripeService = new StripeService();
        this.apiService = new AppointmentService();
        this.options = {
            useCheckout: false,
            showPaymentForm: true,
            ...options
        };
        this.isProcessing = false;
        this.isInitialized = false;

        if (!this.form) {
            console.error('Payment form not found with ID:', formId);
        }
    }

    async initialize() {
        try {
            if (!window.stripe) {
                setTimeout(() => this.initialize(), 100);
                return;
            }

            this.stripeService.stripe = window.stripe;
            await this.setupForm();
            this.setupEventListeners();

            if (this.options.useCheckout) {
                await this.autoProcessPayment();
            }
        } catch (error) {
            console.error('Failed to initialize payment handler:', error);
            this.showError('Unable to load payment system. Please refresh the page and try again.');
        }
    }

    async setupForm() {
        if (!this.options.useCheckout && this.options.showPaymentForm) {
            const existingContainer = document.getElementById('payment-element-container');
            if (existingContainer) {
                await this.createPaymentElement();
            } else {
                const paymentContainer = document.createElement('div');
                paymentContainer.id = 'payment-element-container';
                paymentContainer.innerHTML = `
                    <div class="payment-form">
                        <h5>Payment Information</h5>
                        <div id="payment-element"></div>
                        <div id="payment-message" class="hidden"></div>
                    </div>
                `;
                
                const insertAfter = this.form.querySelector('.form-actions') || this.form;
                insertAfter.insertAdjacentElement('afterend', paymentContainer);
                
                await this.createPaymentElement();
            }
        }
    }
    
    async createPaymentElement() {
        try {
            const appointmentId = this.getAppointmentIdFromUrl();
            
            if (!appointmentId) {
                this.createMockPaymentElement();
                return;
            }
            
            const response = await this.apiService.createPaymentIntent({
                amount: 5000,
                currency: 'usd',
                appointment_id: appointmentId
            });
            
            if (response.success) {
                if (response.data.demo_mode || response.data.client_secret === 'demo_mode') {
                    this.createMockPaymentElement();
                    return;
                }
                
                try {
                    const paymentElement = await this.stripeService.createPaymentElement(response.data.client_secret);
                    const container = document.getElementById('payment-element');
                    if (container) {
                        paymentElement.mount(container);
                        this.addPaymentButton();
                    }
                } catch (stripeError) {
                    console.error('Stripe Elements creation failed:', stripeError);
                    this.createMockPaymentElement();
                }
            } else {
                this.createMockPaymentElement();
            }
        } catch (error) {
            console.error('Failed to create payment element:', error);
            this.createMockPaymentElement();
        }
    }
    
    addPaymentButton() {
        const container = document.getElementById('payment-element');
        if (container) {
            const buttonContainer = document.createElement('div');
            buttonContainer.className = 'text-center mt-4';
            buttonContainer.innerHTML = `
                <button type="button" id="process-payment-btn" class="btn btn-success btn-lg">
                    <i class="fas fa-credit-card me-2"></i>
                    Process Payment - $50.00
                </button>
                <div class="mt-2">
                    <small class="text-muted">
                        <strong>Test Cards:</strong><br>
                        Success: 4242424242424242 | Decline: 4000000000000002 | 3D Secure: 4000002500003155
                    </small>
                </div>
            `;
            
            container.parentNode.appendChild(buttonContainer);
            
            document.getElementById('process-payment-btn').addEventListener('click', () => {
                this.processPayment();
            });
        }
    }
    
    async processPayment() {
        try {
            if (!this.stripeService.elements) {
                throw new Error('Stripe Elements not initialized');
            }
            
            const appointmentId = this.getAppointmentIdFromUrl();
            const response = await this.apiService.createPaymentIntent({
                amount: 5000,
                currency: 'usd',
                appointment_id: appointmentId
            });
            
            if (!response.success) {
                throw new Error('Failed to get payment intent');
            }
            
            const clientSecret = response.data.client_secret;
            
            const { error, paymentIntent } = await this.stripeService.stripe.confirmPayment({
                elements: this.stripeService.elements,
                clientSecret: clientSecret,
                confirmParams: {
                    return_url: window.location.origin + '/payment/success/',
                },
                redirect: 'if_required'
            });
            
            if (error) {
                console.error('Payment failed:', error);
                this.showError('Payment failed: ' + error.message);
            } else {
                this.showSuccess('Payment successful! Redirecting...');
                
                const urlParams = new URLSearchParams(window.location.search);
                const appointmentData = {
                    client_name: urlParams.get('client_name') || '',
                    client_email: urlParams.get('client_email') || '',
                    client_phone: urlParams.get('client_phone') || '',
                    doctor_name: urlParams.get('doctor_name') || '',
                    appointment_date: urlParams.get('appointment_date') || '',
                    appointment_time: urlParams.get('appointment_time') || '',
                    appointment_id: urlParams.get('appointment_id') || ''
                };
                
                sessionStorage.setItem('appointmentData', JSON.stringify(appointmentData));
                
                setTimeout(() => {
                    const successUrl = new URL('/payment/success/', window.location.origin);
                    Object.keys(appointmentData).forEach(key => {
                        if (appointmentData[key]) {
                            successUrl.searchParams.set(key, appointmentData[key]);
                        }
                    });
                    
                    window.location.href = successUrl.toString();
                }, 2000);
            }
        } catch (error) {
            console.error('Payment processing error:', error);
            this.showError('Payment processing failed: ' + error.message);
        }
    }
    
    showSuccess(message) {
        const container = document.getElementById('payment-message');
        if (container) {
            container.innerHTML = `<div class="alert alert-success">${message}</div>`;
            container.classList.remove('hidden');
        }
    }
    
    showError(message) {
        const container = document.getElementById('payment-message');
        if (container) {
            container.innerHTML = `<div class="alert alert-danger">${message}</div>`;
            container.classList.remove('hidden');
        }
    }
    
    createMockPaymentElement() {
        const container = document.getElementById('payment-element');
        if (container) {
            container.innerHTML = `
                <div class="demo-payment-form">
                    <div class="alert alert-info mb-3">
                        <strong>🎯 Demo Payment Form</strong><br>
                        This is a demo payment form that looks like Stripe Elements. In production, real Stripe Elements would be loaded here.
                    </div>
                    
                    <div class="payment-form-fields">
                        <div class="form-group mb-3">
                            <label class="form-label">Card Number</label>
                            <div class="input-group">
                                <input type="text" class="form-control" placeholder="1234 5678 9012 3456" style="font-family: 'Courier New', monospace;">
                                <span class="input-group-text">
                                    <i class="fas fa-credit-card"></i>
                                </span>
                            </div>
                        </div>
                        
                        <div class="row">
                            <div class="col-md-6">
                                <div class="form-group mb-3">
                                    <label class="form-label">Expiry Date</label>
                                    <input type="text" class="form-control" placeholder="MM/YY" style="font-family: 'Courier New', monospace;">
                                </div>
                            </div>
                            <div class="col-md-6">
                                <div class="form-group mb-3">
                                    <label class="form-label">CVC</label>
                                    <input type="text" class="form-control" placeholder="123" style="font-family: 'Courier New', monospace;">
                                </div>
                            </div>
                        </div>
                        
                        <div class="form-group mb-3">
                            <label class="form-label">Cardholder Name</label>
                            <input type="text" class="form-control" placeholder="John Doe">
                        </div>
                        
                        <div class="form-group mb-3">
                            <label class="form-label">Billing Address</label>
                            <input type="text" class="form-control" placeholder="123 Main St, City, State 12345">
                        </div>
                    </div>
                    
                    <div class="payment-methods">
                        <p class="text-muted mb-2">Accepted Payment Methods:</p>
                        <div class="d-flex gap-2">
                            <span class="badge bg-primary">Visa</span>
                            <span class="badge bg-primary">Mastercard</span>
                            <span class="badge bg-primary">American Express</span>
                            <span class="badge bg-primary">Discover</span>
                        </div>
                    </div>
                    
                    <div class="mt-3">
                        <button class="btn btn-success w-100" onclick="simulatePayment()">
                            <i class="fas fa-credit-card me-2"></i>
                            Complete Payment - $50.00
                        </button>
                    </div>
                    
                    <div class="mt-2">
                        <small class="text-muted">
                            <strong>Test Cards:</strong><br>
                            Success: 4242424242424242 | Decline: 4000000000000002 | 3D Secure: 4000002500003155
                        </small>
                    </div>
                    
                    <small class="text-muted d-block mt-2 text-center">
                        <i class="fas fa-info-circle me-1"></i>
                        Demo payment form - click to simulate payment
                    </small>
                </div>
            `;
        }
    }
    
    getAppointmentIdFromUrl() {
        const urlParams = new URLSearchParams(window.location.search);
        return urlParams.get('appointment_id');
    }

    setupEventListeners() {
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        const paymentMethodSelect = this.form.querySelector('select[name="payment_method"]');
        if (paymentMethodSelect) {
            paymentMethodSelect.addEventListener('change', (e) => this.handlePaymentMethodChange(e));
        }
    }

    async handleSubmit(e) {
        e.preventDefault();
        if (this.isProcessing) return;
        this.isProcessing = true;
        this.showLoading(true);

        try {
            if (this.options.useCheckout) {
                await this.autoProcessPayment();
            } else {
                await this.processPayment();
            }
        } catch (error) {
            console.error('Payment submission error:', error);
            this.showError('Payment processing failed. Please try again.');
        } finally {
            this.isProcessing = false;
            this.showLoading(false);
        }
    }

    showLoading(show) {
        const submitButton = this.form.querySelector('button[type="submit"]');
        if (submitButton) {
            submitButton.disabled = show;
            submitButton.textContent = show ? 'Processing...' : 'Submit Payment';
        }
    }

    handlePaymentMethodChange(e) {
        const paymentMethod = e.target.value;
        console.log('Payment method changed to:', paymentMethod);
    }

    async autoProcessPayment() {
        try {
            const appointmentId = this.getAppointmentIdFromUrl();
            if (!appointmentId) {
                throw new Error('No appointment ID found');
            }

            const response = await this.apiService.createPaymentIntent({
                amount: 5000,
                currency: 'usd',
                appointment_id: appointmentId
            });

            if (!response.success) {
                throw new Error('Failed to create payment intent');
            }

            if (this.options.useCheckout) {
                const checkoutUrl = response.data.checkout_url;
                if (checkoutUrl) {
                    window.location.href = checkoutUrl;
                } else {
                    throw new Error('No checkout URL provided');
                }
            }
        } catch (error) {
            console.error('Auto payment processing error:', error);
            this.showError('Payment processing failed. Please try again.');
        }
    }
}

window.PaymentHandler = PaymentHandler;
