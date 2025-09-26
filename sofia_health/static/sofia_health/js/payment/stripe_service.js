/**
 * Stripe Service - Single Responsibility: Handle Stripe frontend operations
 */
class StripeService {
    constructor() {
        this.stripe = null;
        this.elements = null;
        this.paymentElement = null;
        this.isInitialized = false;
    }

    async initialize(publishableKey) {
        if (this.isInitialized) return;

        try {
            // Load Stripe.js
            if (!window.Stripe) {
                await this.loadStripeScript();
            }

            this.stripe = Stripe(publishableKey);
            this.isInitialized = true;
            console.log('Stripe initialized successfully');
        } catch (error) {
            console.error('Failed to initialize Stripe:', error);
            throw error;
        }
    }

    async loadStripeScript() {
        return new Promise((resolve, reject) => {
            const script = document.createElement('script');
            script.src = 'https://js.stripe.com/v3/';
            script.onload = resolve;
            script.onerror = reject;
            document.head.appendChild(script);
        });
    }

    async createPaymentElement(clientSecret, appearance = {}) {
        if (!this.stripe) {
            throw new Error('Stripe not initialized');
        }

        try {
            this.elements = this.stripe.elements({
                clientSecret: clientSecret,
                appearance: {
                    theme: 'stripe',
                    ...appearance
                }
            });

            this.paymentElement = this.elements.create('payment');
            return this.paymentElement;
        } catch (error) {
            console.error('Failed to create payment element:', error);
            throw error;
        }
    }

    async confirmPayment(clientSecret, returnUrl = null) {
        if (!this.stripe || !this.elements) {
            throw new Error('Stripe elements not initialized');
        }

        try {
            const { error, paymentIntent } = await this.stripe.confirmPayment({
                elements: this.elements,
                clientSecret: clientSecret,
                confirmParams: {
                    return_url: returnUrl || window.location.origin + '/payment/success/',
                },
                redirect: 'if_required'
            });

            if (error) {
                throw error;
            }

            return paymentIntent;
        } catch (error) {
            console.error('Payment confirmation failed:', error);
            throw error;
        }
    }

    async redirectToCheckout(sessionId) {
        if (!this.stripe) {
            throw new Error('Stripe not initialized');
        }

        try {
            const { error } = await this.stripe.redirectToCheckout({
                sessionId: sessionId
            });

            if (error) {
                throw error;
            }
        } catch (error) {
            console.error('Checkout redirect failed:', error);
            throw error;
        }
    }

    getPaymentElement() {
        return this.paymentElement;
    }

    destroy() {
        if (this.paymentElement) {
            this.paymentElement.destroy();
            this.paymentElement = null;
        }
        if (this.elements) {
            this.elements = null;
        }
    }
}
