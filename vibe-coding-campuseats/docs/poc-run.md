# Live run through the gateway

Run on 23 Dec 2026 with `docker compose up` (Postgres for each service, demo data seeded). Requests go to the gateway on port 8000. Token shortened.

### Health through the gateway

```
GET /api/restaurants/health
-> 200
{
  "status": "ok",
  "service": "catalog"
}
```

### Health through the gateway

```
GET /api/orders/health
-> 200
{
  "status": "ok",
  "service": "order"
}
```

### CE-2: restaurants, no token needed

```
GET /api/restaurants/
-> 200
[
  {
    "id": 1,
    "name": "Cafeteria Al Irfane",
    "location": "Main building"
  },
  {
    "id": 2,
    "name": "Pizza Corner",
    "location": "Student residence"
  }
]
```

### CE-2: menu with an unavailable item

```
GET /api/restaurants/1/menu
-> 200
[
  {
    "id": 1,
    "name": "Tajine poulet",
    "price_centimes": 3500,
    "available": true
  },
  {
    "id": 2,
    "name": "Harira",
    "price_centimes": 1200,
    "available": true
  },
  {
    "id": 3,
    "name": "Salade marocaine",
    "price_centimes": 1500,
    "available": false
  }
]
```

### CE-2: unknown restaurant

```
GET /api/restaurants/999/menu
-> 404
{
  "error": {
    "code": "RESTAURANT_NOT_FOUND",
    "message": "Restaurant 999 not found."
  }
}
```

### Sign up

```
POST /api/users/signup  {"email": "poc1798019894@campuseats.ma", "name": "Demo Student", "password": "poc-pass-123"}
-> 201
{
  "id": 2,
  "email": "poc1798019894@campuseats.ma",
  "name": "Demo Student"
}
```

### Log in

```
POST /api/users/login  {"email": "poc1798019894@campuseats.ma", "password": "poc-pass-123"}
-> 200
{
  "access_token": "eyJhbGciOiJI...",
  "token_type": "bearer"
}
```

### CE-4: no token

```
POST /api/orders/  {"restaurant_id": 1, "items": [{"menu_item_id": 1, "quantity": 2}]}
-> 401
{
  "error": {
    "code": "UNAUTHORIZED",
    "message": "A valid Bearer token is required."
  }
}
```

### CE-4: client sends a price

```
POST /api/orders/  {"restaurant_id": 1, "items": [{"menu_item_id": 1, "quantity": 2, "unit_price_centimes": 1}]}  (with token)
-> 422
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "body.items.0.unit_price_centimes: Extra inputs are not permitted"
  }
}
```

### CE-4: unavailable item

```
POST /api/orders/  {"restaurant_id": 1, "items": [{"menu_item_id": 3, "quantity": 1}]}  (with token)
-> 409
{
  "error": {
    "code": "ITEM_UNAVAILABLE",
    "message": "Salade marocaine is not available right now."
  }
}
```

### CE-4: order priced by the catalog (2 x 35.00 + 12.00 = 82.00 MAD)

```
POST /api/orders/  {"restaurant_id": 1, "items": [{"menu_item_id": 1, "quantity": 2}, {"menu_item_id": 2, "quantity": 1}]}  (with token)
-> 201
{
  "id": 4,
  "restaurant_id": 1,
  "status": "PENDING",
  "total_centimes": 8200,
  "created_at": "2026-12-23T09:58:14.601261Z",
  "items": [
    {
      "menu_item_id": 1,
      "name": "Tajine poulet",
      "unit_price_centimes": 3500,
      "quantity": 2
    },
    {
      "menu_item_id": 2,
      "name": "Harira",
      "unit_price_centimes": 1200,
      "quantity": 1
    }
  ]
}
```

### CE-5: my orders

```
GET /api/orders/mine  (with token)
-> 200
[
  {
    "id": 4,
    "restaurant_id": 1,
    "status": "PENDING",
    "total_centimes": 8200,
    "created_at": "2026-12-23T09:58:14.601261Z",
    "items": [
      {
        "menu_item_id": 1,
        "name": "Tajine poulet",
        "unit_price_centimes": 3500,
        "quantity": 2
      },
      {
        "menu_item_id": 2,
        "name": "Harira",
        "unit_price_centimes": 1200,
        "quantity": 1
      }
    ]
  }
]
```

### Review fix CE-13: boolean quantity

```
POST /api/orders/  {"restaurant_id": 1, "items": [{"menu_item_id": 1, "quantity": true}]}  (with token)
-> 422
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "body.items.0.quantity: Input should be a valid integer"
  }
}
```

### Review fix CE-11: huge id

```
GET /api/restaurants/99999999999/menu
-> 422
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "path.restaurant_id: Input should be less than or equal to 2147483647"
  }
}
```

### CE-4: catalog stopped

```
POST /api/orders/  {"restaurant_id": 1, "items": [{"menu_item_id": 1, "quantity": 1}]}  (with token)
-> 503
{
  "error": {
    "code": "CATALOG_UNAVAILABLE",
    "message": "The catalog service is not answering."
  }
}
```

### Nothing was saved while catalog was down

```
GET /api/orders/mine  (with token)
-> 200
1 order(s), same as before
```

### Review fix CE-12: order service is not published on the host

```
GET http://localhost:8003/orders/mine  (X-User-Id spoofing attempt)
-> connection refused (URLError)
```
