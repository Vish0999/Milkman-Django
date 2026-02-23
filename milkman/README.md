# Milkman API Project

A comprehensive RESTful API for managing milk distribution, customers, deliveries, and subscriptions. Built with Django and Django REST Framework.

## Features

1.  **User Management**: Extended user profiles with phone and address.
2.  **Customer Management**: Manage customer details.
3.  **Milk Category Management**: Manage milk types (Cow, Buffalo, Ghee) and prices.
4.  **Milk Quantity Tracking (Deliveries)**: Track daily deliveries, calculate prices, and generate monthly reports.
5.  **Subscription Management**: Manage delivery schedules with pause/resume functionality.

## Tech Stack

-   **Framework**: Django 6.0.2
-   **API**: Django REST Framework
-   **Authentication**: JWT (JSON Web Tokens)
-   **Documentation**: Swagger / OpenAPI (drf-yasg)
-   **Database**: SQLite (Default)

## Setup & Installation

1.  **Install Dependencies**:
    ```bash
    pip install djangorestframework djangorestframework-simplejwt drf-yasg django-filter
    ```

2.  **Run Migrations**:
    ```bash
    python manage.py makemigrations core
    python manage.py migrate
    ```

3.  **Create Superuser**:
    ```bash
    python manage.py createsuperuser
    ```

4.  **Run Server**:
    ```bash
    python manage.py runserver
    ```

## API Documentation

Interactive API documentation is available at:
-   **Swagger UI**: [http://127.0.0.1:8000/swagger/](http://127.0.0.1:8000/swagger/)
-   **ReDoc**: [http://127.0.0.1:8000/redoc/](http://127.0.0.1:8000/redoc/)

## Authentication

The API uses JWT Authentication.
1.  **Get Token**: POST to `/api/token/` with `username` and `password`.
2.  **Use Token**: Include the token in the `Authorization` header: `Bearer <access_token>`.

## Key Endpoints

-   `/api/users/`
-   `/api/customers/`
-   `/api/categories/`
-   `/api/deliveries/`
    -   `GET /api/deliveries/daily_update/?date=YYYY-MM-DD`
    -   `GET /api/deliveries/monthly_report/?month=YYYY-MM&customer=<id>`
-   `/api/subscriptions/`
    -   `POST /api/subscriptions/<id>/pause/`
    -   `POST /api/subscriptions/<id>/resume/`
