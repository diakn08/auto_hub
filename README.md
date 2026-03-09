# AutoMarket Marketplace

AutoMarket is a Django-based marketplace for buying and selling cars. This project aims to provide a platform where users can view cars, post ads, order cars, and communicate through a chat feature.

## Features

- **View Cars**: Users can browse through a list of available cars with detailed information.
- **Post Ads**: Sellers can create ads for their cars, including all relevant details.
- **Order Cars**: Buyers can place orders for cars they are interested in.
- **Chat Functionality**: A built-in chat feature allows buyers and sellers to communicate directly.

## Project Structure

```
automarket/
├── automarket/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── cars/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── forms.py
├── ads/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── forms.py
├── orders/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── forms.py
├── chat/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── forms.py
├── templates/
│   ├── base.html
│   ├── cars/
│   ├── ads/
│   ├── orders/
│   └── chat/
├── static/
│   ├── css/
│   └── js/
├── manage.py
└── requirements.txt
```

## Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd automarket
   ```

2. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

3. Run migrations:
   ```
   python manage.py migrate
   ```

4. Start the development server:
   ```
   python manage.py runserver
   ```

## Usage

- Navigate to `http://127.0.0.1:8000/` to access the marketplace.
- Users can register, log in, and start posting ads or browsing available cars.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any improvements or features.

## Deployment on Vercel

The project is pre-configured for one-click deployment to [Vercel](https://vercel.com).

1. Push your code to a Git repository (GitHub/GitLab/Bitbucket).
2. Create a new project on Vercel and import the repository.
3. Add environment variables in the Vercel dashboard:
   - `DJANGO_SECRET_KEY` — a secure secret key
   - `DJANGO_DEBUG` — set to `False` for production
   - `DJANGO_ALLOWED_HOSTS` — comma-separated hostnames (e.g. `your-app.vercel.app`)
4. Vercel uses `vercel.json` to route all requests through `automarket/wsgi.py` and serves static files under `/static/`.
5. The `requirements.txt` file lists dependencies, including `whitenoise` for static assets.

> **Tip:** run `python manage.py collectstatic` locally before deployment to verify static assets and avoid build-time surprises.

## License

This project is licensed under the MIT License. See the LICENSE file for details.
dscjnnvh
decw