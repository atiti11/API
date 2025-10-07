# API Documentation

This API provides endpoints for managing customers, communications, analytics, and health checks.

## Base URL

```
http://localhost:8000/api/v1/
```

## Endpoints

### Health Check

- **GET** `/health`
  - Returns API status.

### Customers

- **GET** `/customers`
  - List all customers.
- **POST** `/customers`
  - Create a new customer.
- **GET** `/customers/{customer_id}`
  - Get customer details.
- **PUT** `/customers/{customer_id}`
  - Update customer information.
- **DELETE** `/customers/{customer_id}`
  - Delete a customer.

### Communications

- **POST** `/communications/email`
  - Send an email to a customer.
- **POST** `/communications/sms`
  - Send an SMS to a customer.

### Analytics

- **GET** `/analytics`
  - Get analytics data.

## Authentication

Some endpoints may require an API key. Include it in the request header:

```
Authorization: Bearer <API_KEY>
```

## Error Handling

- All errors return JSON with `detail` and appropriate HTTP status code.

## Example Request

```bash
curl -X GET "http://localhost:8000/api/v1/customers" -H "Authorization: Bearer <API_KEY>"
```

---

Refer to the source code for detailed request/response schemas.