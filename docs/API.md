# API Documentation

This API provides endpoints for managing customers, communications, analytics, and health checks.

## Base URL

```
http://localhost:8000/api/v1/
```

## Endpoints

### Send Email (live)

- **POST** `/v1/send-email`
  - Sends an email whose content is built by the caller. Each recipient gets a separate copy.
  - Request body (JSON):

| Field     | Type            | Required | Notes                                   |
|-----------|-----------------|----------|-----------------------------------------|
| `api_key` | string          | yes      | Active API key from the `api_keys` table |
| `to`      | list of emails  | yes      | 1 to 50 addresses, duplicates removed   |
| `subject` | string          | yes      | Single line, max 200 characters         |
| `html`    | string          | yes      | HTML body                               |
| `text`    | string          | no       | Plain-text fallback                     |

  - Responses: `200` with `success`, `message`, `emails_sent`, `failed_recipients`
    (`success` is false when some recipients failed); `403` invalid API key;
    `422` invalid body; `502` no recipient could be reached.

```bash
curl -X POST "https://<app>.fly.dev/v1/send-email"   -H "Content-Type: application/json"   -d '{"api_key": "<API_KEY>", "to": ["someone@example.com"], "subject": "Hello", "html": "<p>Hi!</p>", "text": "Hi!"}'
```

### Send Form (live)

- **POST** `/v1/send-form`
  - Sends a form submission to all collaborators linked to the API key.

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