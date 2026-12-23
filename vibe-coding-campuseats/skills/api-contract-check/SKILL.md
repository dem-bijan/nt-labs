---
name: api-contract-check
description: Check who depends on a route or event before it changes. Use before adding, renaming or removing a field, status code, error code or path on any CampusEats route or RabbitMQ event, and before any ticket where one service calls another (for example order calling catalog). Also use when the user asks "what would break if...".
---

1. Name the contract being touched: method and path (or event name), the
   request fields, the response fields and the error codes.
2. Find every consumer. Search the repo through the GitHub connector for the
   path, the event name and the environment variable that points to the
   service (CATALOG_URL, ORDER_URL...). Include the gateway's PUBLIC_ROUTES
   and SERVICE_URLS. If the connector is not available, ask the user to
   attach the client code of every other service and the gateway.
3. Make a table: consumer, file and line, fields or codes it relies on.
4. For the planned change, list what breaks for each consumer: removed or
   renamed fields, type changes (for example centimes as int vs float),
   new required fields, changed status codes, auth changes at the gateway.
5. Say whether the change is backward compatible. If not, propose the
   smallest compatible version (add a field instead of renaming, keep the
   old code for one release).
6. Write the result as a comment for the Jira ticket. Do not write code in
   this skill; hand over to work-ticket once the user agrees.
