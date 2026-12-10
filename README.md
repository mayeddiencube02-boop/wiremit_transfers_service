# Wiremit Transfer Service Platform 

First version of a transfers service whereby customers send USD to saved recipients.
Wiremit charges 3% of the amount, minimum USD 2.00. Amounts must be between
USD 10 and USD 1,000. The customer pays the amount plus the fee.


# SETUP 

- I will follow the procedure as follows 
-  Python + FastAPI + Postgresql + Pytest
- -Python + FastAPI: validates input automatically and generates interactive docs at `/docs`.
-PostgreSQL via psycopg: I wrote plain SQL with parameters, so every query is visible and explainable.
- pytest: for automated tests against a real database.
# First checked all my applications are up and installed in my powershell as follows 
# Windows PowerShell 5.1  git --version
#>> python --versionsoft Corporation. All rights reserved.
#>> docker --version
#>> docker compose version
git version 2.55.0.windows.4
Python 3.14.7
Docker version 29.5.3, build d1c06ef
Docker Compose version v5.1.4

## GITHUP ACTIONS 

Next was my github actions ( creating a repository in GITHUB AND pushing + commiting)
git add .
git commit -m "Initial project structure and gitignore"
git branch -M main
git remote add origin https://github.com/mayeddiencube02-boop/wiremit_transfers_service.git
git push -u origin main

- Everything was succesfull and my readdme file anf gitignore where now appearing on my Github repository meaning my repository was created


## How to start

You need Docker Desktop (or Docker Engine with the Compose plugin).

```bash
git clone https://github.com/mayeddiencube02-boop/wiremit_transfers_service.git
cd wiremit_transfers_service
cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env
docker compose up --build
```

That one command builds the API, starts PostgreSQL, creates the tables from
`db/schema.sql` and loads the sample data from `db/seed.sql`.

- Health check: http://localhost:8000/health
- Interactive API docs (try every endpoint): http://localhost:8000/docs

To stop and wipe the database for a clean start:

```bash
docker compose down -v
```

The schema and seed only load when the database volume is empty, which is why
`down -v` is the way to reset.

### TASK 1 DATABASE

- First i created 3 files under db which is schema.sql , seed.sql   , and queries.sql 

# schema.sql

- Created 3 tables including customers , transfers and recipients 

# Reasons why i used the data types in the tables 

- BIGINT GENERATED ALWAYS AS IDENTITY is the modern Postgres way to auto-number rows (preferred over SERIAL) 
- NUMERIC(12,2) is exact decimal storage. FLOAT stores approximations, so 0.1 + 0.2 can become 0.30000000000000004, which is unacceptable for money.
- TIMESTAMPTZ stores time with timezone, so "older than 1 hour" is correct regardless of server location.
- CHECK on status and amount means that even if the API has a bug, the database refuses bad data. 
- CHECK (total = amount + fee) stops inconsistent money rows.
--- NB -- The composite foreign key is the strongest part of this schema. UNIQUE (id, customer_id) on recipients lets transfers reference the pair, so the database itself guarantees a transfer can never use someone else's recipient.
- Indexes speed up the "customer's transfers, newest first" endpoint and the status filter.
 TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    -- lets transfers prove "this recipient belongs to this customer"

# seed.sql

# Reasons 

- Dates are relative to NOW(), so the PENDING-older-than-1-hour query always returns rows, whenever the reviewers run it.
- The data has deliberate test cases as with one customer with no transfers, one PENDING transfer only 30 minutes old (it must be excluded from query a), all four statuses, two old transfers from previous months (to prove query b filters by month), and fees that match your fee rules (the 10 and 50 amounts show the minimum fee kicking in).
- The data was made up using random names 

# queries.sql

# Reasons 

- (a) Three-way JOIN to get both names. NOW() - INTERVAL '1 hour' is "one hour ago", so created_at < that means older than an hour.
- (b) DATE_TRUNC('month', NOW()) gives the first moment of this month. Using >= start and < next month's start is the correct range pattern (it avoids edge-case bugs at month end). GROUP BY plus SUM aggregates per customer, and ORDER BY ... DESC puts the highest first. The brief doesn't say which statuses count, so I made an assumption.
- (c) NOT EXISTS finds customers with no matching transfer. It's safe and clear, and it's the standard alternative to LEFT JOIN ... IS NULL.

- Expected results: (a) transfers 2, 6 and 9, (b) Rutendo 1500.00 / 45.00, Eddie 475.00 / 14.25, Kelvin 60.00 / 4.00, (c) Naomi Matavire.

# TROUBLESHOOTING 

--- My docker desktop had a problem with visualization supoort that did not detected 
--- Did some troubleshooting and managed to get it running 


# LOADING MY 3 FILES INTO POSTGRESQL VIA DOCKER 


### How I tested it

- Ran Postgres 16 in Docker and loaded the schema, seed data and queries.
- Query (a) returned only PENDING transfers older than 1 hour.
- Query (b) returned totals per customer for this month, highest first.
- Query (c) returned the customer with no transfers.
- I tried to insert a transfer using another customer's recipient. The database rejected it with a foreign key violation, which proves the composite key works.


### TASK 2 ( Fixing Fee Calculation )

- The first bug i noticed was the percentage error 0,3 thats 30% but the rule is 3% which is 0,03
- The round fee where it rounds to a whole number yet 4,50 rounds to 5 and should round to 2 decimals places 
- Amounts should be between 10 to 1000 so there is no validation and we should raise value error
- floats carry tiny binary errors so we should use decimal 
- Also the fee ==2 which compares but wont affect anything , so the minimum fee is not applied so i will use Use max(fee, MIN_FEE)
- Tests (`tests/test_fees.py`, 14 tests): the five expected results from the brief
(10, 50, 66.67, 100, 1000), boundary cases around the minimum fee, a half-up rounding
case, int/float/string inputs, and rejection of 9.99, 0, -5, 1000.01 and 5000.


### TASK 3  ( BULDING AN API ON TOP THE DATABASE WITH THE ENDPOINTS)

- I will use the plan as follows 
- first creating an database connection using the file app/db.py which reads settings from the environment variables that will be later used in task 4 
- create the API which is the  app/main.py for the 5 endpoints and validation
- lastly create  Tests which is tests/conftest.py and tests/test_api.py	that prove the endpoints work, including invalid input

- Next installed the following packages using the requiremnts.txt

- created the files 

- `app/db.py`: opens a database connection. All settings come from environment variables
  (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`). The password has no default,
  so it can never be hard-coded in the repo.
- `app/main.py`: the five endpoints, request/response models and error handling.
- `app/fees.py`: the fee function from Task 2, reused by the API so the rule lives in one place.

### Endpoints

- Endpoint + Behaviour 

`GET /health`  Runs `SELECT 1`. Returns `{"status":"ok"}`, or 503 if the database is unreachable. 
`POST /transfers`  Validates input, calculates fee and total, saves as PENDING, returns 201. Invalid input returns 400 with a clear message. 
`GET /transfers/{id}`  Returns the transfer, or 404. 
`PATCH /transfers/{id}/cancel`  Cancels a PENDING transfer. 404 if missing, 409 if not PENDING. 
`GET /customers/{id}/transfers`  Newest first, optional `?status=` filter. 404 for an unknown customer. 

# Envirnment and running the tests

- $env:DB_PASSWORD = "changeme"
- python -m uvicorn app.main:app --reload

# TROUBLESHOOTING 
- My API  was failing to connect with my postgress database so i had to do some troubleshooting , my docker had different password as compared to my vs code 

- After all my api connected and tested with the following 

- {"customerId":1,"recipientId":1,"amount":100} showing the response 	201, fee "3.00", total "103.00"

- {"customerId":1,"recipientId":1,"amount":5} showing the response 400 with a clear message

- {"customerId":1,"recipientId":3,"amount":100} showing the response	400, recipient doesn't belong to customer 1

## CREACTION OF TESTS

- Ran the following tests 

- code tests\conftest.py (is the shared setup. Pytest loads it automatically, and it provides two helpers to every test:)
- code tests\test_api.py (holds the 19 API tests, grouped by endpoint)
- The Result was 33 passed.


### TASK 4  WRITING A DOCKERFILE FOR THE API

-## Task 4: Run it anywhere

- I generated the following files using claude and the previous workflow yml file i had on my project 

- `Dockerfile`: builds the API image.
- `docker-compose.yml`: starts the API and PostgreSQL with one command.
- `.env.example`: template for settings (fake values). `.env` is git-ignored.
- `.dockerignore`: keeps `.env`, `.venv`, `.git` and tests out of the image.
- `.github/workflows/ci.yml`: runs the tests on every push and pull request.

### Decisions and why

- `python:3.12-slim`: pinned version, small image, predictable builds.
- `requirements.txt` copied before the code: Docker caches the install layer, so rebuilds are fast when only code changes.
- Non-root user: limits the damage if the app were ever compromised.
- `--host 0.0.0.0`: lets the app be reached from outside the container.
- Schema and seed load automatically: both files are mounted into Postgres's `docker-entrypoint-initdb.d`, which runs them in name order on first start.
- Healthcheck + `depends_on: service_healthy`: the API only starts once Postgres accepts connections, which avoids a startup race.
- Settings from environment variables: no password appears in code or YAML. `DB_HOST=db` is the compose service name.
- CI: GitHub starts a throwaway Postgres, loads `schema.sql`, and runs pytest. The tests create their own data, so they need no seed. The CI password is a throwaway value for a database that exists only during the run.
- Init scripts run only on an empty volume, so reset with `docker compose down -v`.


## Assumptions i made

- I assumed that FAILED and CANCELLED transfers are excluded because no money moved.--
- Query (b) excludes FAILED and CANCELLED transfers, since no money moved.
- A recipient belongs to exactly one customer, as the brief states.
- An unknown customer or recipient on `POST /transfers` returns 400, because it is invalid input.
- A recipient belonging to a different customer returns 400.
- Amounts may have at most 2 decimal places.
- An unknown customer on the list endpoint returns 404.
- Sample data is entirely made up.

# What i will improve and do next 

- Authentication and authorisation, so a customer can only see and cancel their own
  transfers.
- Idempotency keys on `POST /transfers`, so a retried request cannot create a
  duplicate transfer.
- Splitting the customer transfers list into pages
- Connection pooling instead of one connection per request.
- Structured logging, metrics and request IDs for production debugging.
- Status transitions (PENDING to PAID or FAILED) with an audit trail of changes.
- A web or Flutter screen to create and view transfers.


# What I didn't finish

- The optional web page or Flutter screen. I chose to put the time into the backend,
  database and DevOps.
- Transfers are created as PENDING only. Nothing moves them to PAID or FAILED, because
  there is no payment provider in the brief.
- Endpoints for creating customers and recipients (they come from the sample data).

# How to run tests

The tests run against a real PostgreSQL database. Each test creates its own
customers and recipients and deletes them afterwards, so they do not depend on the
sample data and work on an empty database.

```bash
# 1. Start a throwaway Postgres and load the schema
docker run --name wiremit-test-pg -e POSTGRES_PASSWORD=changeme -p 5432:5432 -d postgres:16
# wait a few seconds, then:
docker exec -i wiremit-test-pg psql -U postgres < db/schema.sql

# 2. Install dependencies and run
python -m venv .venv
source .venv/bin/activate     # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
export DB_PASSWORD=changeme   # Windows PowerShell: $env:DB_PASSWORD = "changeme"
python -m pytest -v
```

Result: **33 tests pass** (14 fee tests, 19 API tests). The same tests run in CI on
every push (see `.github/workflows/ci.yml`).

# PROJECT LAYOUT

```
app/
  db.py        database connection (settings from environment variables)
  fees.py      fee calculation (Task 2)
  main.py      the API endpoints (Task 3)
db/
  schema.sql   tables and constraints (Task 1)
  seed.sql     sample data
  queries.sql  the three required queries
tests/
  conftest.py  shared fixtures
  test_fees.py unit tests for the fee function
  test_api.py  endpoint tests
Dockerfile, docker-compose.yml, .env.example, .github/workflows/ci.yml
```

# Where I focused and why

I attempted every task and got each part working at a basic level, then spent most
of my time on Task 3 and Task 4 on bulding the API and creating the dockerfile as there was a lot of troubleshooting that i had to make due to my system probles and still learning on the creaction of tests. I also put effort into DevOps Docker, one command
startup with automatic schema loading, and CI. I did not build the optional web or
mobile screen since i had spent more than 4 hours of the required time , hence i used approximately 5 hours and 30 minutes on the project.

