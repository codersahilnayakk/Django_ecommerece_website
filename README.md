# Online Shopping Cart - Django Web Application

A complete Django e-commerce application with product reviews, recommendations, secure payments (Stripe), and a comprehensive admin panel.

## Features

### User Features
- **Homepage** with featured products, top-rated items, and popular products
- **Product Browsing** with category filters and search functionality
- **Product Details** with images, descriptions, ratings, and reviews
- **Shopping Cart** with add, remove, and update quantity functionality
- **Secure Checkout** with Stripe payment integration
- **User Authentication** (register, login, logout, password reset)
- **User Dashboard** to view orders and reviews
- **Product Reviews** - users can add, edit, and delete their own reviews
- **Product Recommendations** - similar products based on category

### Admin Features
- **Django Admin Panel** with customizations
- Manage products, categories, and users
- Moderate reviews (approve/delete)
- Manage orders and payments
- Search, filters, and ordering in admin views

## Technology Stack

- **Framework:** Django 4.2+
- **Language:** Python 3.10+
- **Database:** SQLite (development)
- **Frontend:** HTML + Custom CSS (no Bootstrap/Tailwind)
- **Payment Gateway:** Stripe (test mode)

## Installation

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or navigate to the project directory:**
   ```bash
   cd django
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables:**
   - Copy `.env.example` to `.env`:
     ```bash
     copy .env.example .env  # Windows
     # or
     cp .env.example .env   # macOS/Linux
   ```
   - Edit `.env` and add your configuration:
     ```
     SECRET_KEY=your-secret-key-here
     DEBUG=True
     STRIPE_PUBLISHABLE_KEY=pk_test_your_publishable_key_here
     STRIPE_SECRET_KEY=sk_test_your_secret_key_here
     STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret_here
     ```
   - Generate a Django secret key:
     ```bash
     python manage.py shell -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
     ```
   - Get Stripe test keys from [Stripe Dashboard](https://dashboard.stripe.com/test/apikeys)

6. **Run migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

7. **Create a superuser (admin account):**
   ```bash
   python manage.py createsuperuser
   ```

8. **Collect static files:**
   ```bash
   python manage.py collectstatic --noinput
   ```

9. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

10. **Access the application:**
    - Homepage: http://127.0.0.1:8000/
    - Admin Panel: http://127.0.0.1:8000/admin/

## Usage

### Creating Products

1. Log in to the admin panel at `/admin/`
2. Navigate to **Store > Products**
3. Click **Add Product**
4. Fill in the product details:
   - Name, Category, Description
   - Price, Stock quantity
   - Upload an image (optional)
5. Click **Save**

### Creating Categories

1. In the admin panel, go to **Store > Categories**
2. Click **Add Category**
3. Enter the category name (slug will be auto-generated)
4. Click **Save**

### Testing Payments

The application uses Stripe test mode. Use these test card numbers:

- **Success:** 4242 4242 4242 4242
- **Decline:** 4000 0000 0000 0002
- Use any future expiry date (e.g., 12/25)
- Use any 3-digit CVV (e.g., 123)

### Password Reset

Password reset emails are sent to the console (for testing). Check your terminal/console for the reset link.

## Project Structure

```
django/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── shop/                  # Main project directory
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── store/                 # Main app directory
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── context_processors.py
├── templates/             # HTML templates
│   ├── base.html
│   └── store/
│       ├── home.html
│       ├── product_list.html
│       ├── product_detail.html
│       ├── cart.html
│       ├── checkout.html
│       ├── payment.html
│       ├── order_confirmation.html
│       ├── login.html
│       ├── register.html
│       ├── dashboard.html
│       └── password_reset*.html
└── static/                # Static files
    └── css/
        └── style.css
```

## Models

- **Category** - Product categories with name and slug
- **Product** - Products with name, category, description, price, stock, image
- **Review** - User reviews with rating (1-5) and comment
- **CartItem** - Shopping cart items with user, product, and quantity
- **Order** - Orders with user, total amount, shipping address, and status
- **OrderItem** - Individual items in an order
- **Payment** - Payment records linked to orders with Stripe payment ID

## Admin Panel Customizations

- Custom admin site header and title
- Image previews for products
- Inline order items in order admin
- Search and filter capabilities
- Custom list displays with relevant information
- Review moderation (approve/delete)

## Security Notes

- Never commit `.env` file to version control
- Use strong `SECRET_KEY` in production
- Set `DEBUG=False` in production
- Use environment variables for sensitive data
- Implement proper HTTPS in production
- Use Stripe webhooks for production payment verification

## Development Notes

- Static files are served automatically in development mode
- Media files (product images) are stored in `/media/` directory
- Database is SQLite for development (use PostgreSQL for production)
- Email backend is set to console for testing (configure SMTP for production)

## Troubleshooting

### Static files not loading
- Run `python manage.py collectstatic`
- Ensure `DEBUG=True` in settings
- Check `STATIC_URL` and `STATICFILES_DIRS` in settings.py

### Images not displaying
- Create `/media/` directory in project root
- Ensure `MEDIA_URL` and `MEDIA_ROOT` are configured
- Check file permissions

### Stripe payment errors
- Verify Stripe keys in `.env` file
- Ensure you're using test keys (start with `pk_test_` and `sk_test_`)
- Check Stripe dashboard for API logs

## License

This project is for educational purposes.

## Author

Created as a complete Django e-commerce application with all requested features.



