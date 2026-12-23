---
name: work-ticket
description: Implement a Jira ticket from project CE end to end. Use when the user gives a ticket key like CE-12.
---

1. Fetch the ticket with the Atlassian connector. Read its
   description, acceptance criteria and linked issues.
2. If the acceptance criteria are missing or ambiguous, STOP and list
   your questions. Post them as a comment on the ticket.
3. Move the ticket to In Progress. Tell the user the branch name:
   CE-<n>-<slug>.
4. Write a short plan (files to touch, tests to add). Ask the user
   to attach the current versions of those files, and wait for
   approval of the plan.
5. Write the tests from the acceptance criteria first, then the code.
   Give complete files with paths, then the commands to run.
6. When the user pastes test or lint output, fix only what it shows.
   Repeat until the user confirms make test and make lint pass.
7. Draft the commit message "CE-<n>: <summary>" and a pull request
   description that links the ticket.
8. When the user gives the PR link, comment on the ticket (what
   changed, the PR link, how it was tested) and move it to In Review.
