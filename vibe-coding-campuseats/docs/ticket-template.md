# Ticket template

Use this description for every story or task in Jira project CE.

```markdown
**As a** <who>, **I want** <what> **so that** <why>.

**Acceptance criteria**
- <request> returns <status> with <body>.
- <error case> returns <status> with error code <UPPER_SNAKE_CASE>.
- <rule the code must respect>.

**Out of scope**: <what this ticket does not do>.
**Service**: <service>   **Points**: <1, 2, 3 or 5>
```

## Example

```markdown
**As a** student, **I want** to see the menu of a restaurant
**so that** I can choose what to order.

**Acceptance criteria**
- GET /api/restaurants/{id}/menu returns 200 with a list of items
  (id, name, price_centimes, available).
- Unknown restaurant id returns 404 with error code RESTAURANT_NOT_FOUND.
- Unavailable items are included with available=false.
- Response time under 200 ms for 100 items (local Docker).

**Out of scope**: images, search, pagination.
**Service**: catalog   **Points**: 3
```

## Checklist (INVEST)

- **I**ndependent: can be done without waiting for another open ticket.
- **N**egotiable: describes the need, not the code.
- **V**aluable: a user or another service benefits when it ships.
- **E**stimable: you can give it points.
- **S**mall: 5 points or less.
- **T**estable: every acceptance criterion can become a test.
