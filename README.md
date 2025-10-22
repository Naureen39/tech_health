# Tech Health - Appointment Booking System

A Django-based healthcare appointment booking system with integrated Stripe payment processing.

## How to Run the Project

### Prerequisites
- Python 3.8+
- pip

### Setup
1. **Clone the repository**
   ```bash
   git clone https://github.com/hatchways-community/tech-health-engineer-4004e679f1414223b57aea24faea8af7.git
   cd tech-health-engineer-4004e679f1414223b57aea24faea8af7
   ```

2. **Install dependencies**
   ```bash
   pip3 install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env.example local.env
   # Edit local.env with your configuration
   ```

4. **Run migrations**
   ```bash
   python3 manage.py migrate
   ```

5. **Start the development server**
   ```bash
   python3 manage.py runserver
   ```

6. **Access the application**
   - Open http://localhost:8000 in your browser

## Stripe Integration

### How it Works
- **Payment Flow**: Users book appointments → redirected to payment page → Stripe Elements for card input → payment processing
- **Demo Mode**: When Stripe keys are not configured, the system shows a demo payment form
- **Mock Payments**: In development, users can simulate payments without real Stripe transactions

### Configuration
1. **Get Stripe Keys**: Sign up at https://stripe.com and get your test keys
2. **Update Environment**: Add your keys to `local.env`:
   ```
   STRIPE_PUBLISHABLE_KEY=pk_test_your_key_here
   STRIPE_SECRET_KEY=sk_test_your_key_here
   STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret_here
   ```

### Test Cards
- **Success**: 4242424242424242
- **Decline**: 4000000000000002
- **3D Secure**: 4000002500003155

## Part 2: Problem-Solving & Communication

### Scaling to Thousands of Daily Bookings

Honestly, if we hit thousands of bookings per day, the current setup would probably crash. The two things I'd tackle first are the database and caching. Right now we're using SQLite which is great for development but terrible for multiple users hitting it at once. I'd switch to PostgreSQL and add proper indexes on the fields we query most - like appointment times and doctor IDs. The second thing is caching. Every time someone loads the booking page, we're hitting the database to get available time slots. That's crazy when the data barely changes. I'd throw Redis in front of it to cache the time slots for 5-10 minutes. These two changes alone would probably handle 10x the traffic we have now, and they're not that expensive to implement.

### Communicating with Non-Technical Founders

I focus on translating technical work into business impact and always provide clear options with trade-offs. For progress updates, I explain the "why" behind what I'm building - instead of "implementing Redis caching," I say "we're making the booking page load 3x faster so customers don't abandon their appointments." When there are blockers, I present the business risk first, then offer 2-3 concrete solutions with realistic timelines and costs. For example: "Our payment system is failing for international customers, which could cost us 15% of revenue. Option A: Fix the current integration in 2 days (free but might break again). Option B: Switch to Stripe's international solution in 1 week ($300 setup but more reliable). Option C: Build a custom solution in 3 weeks ($2000 but gives us full control. What's your priority - speed, cost, or reliability?" I'm transparent about what I know versus what needs research, and I always follow up with next steps.


# tech_health
