# Wiremit Transfer Service Platform 

# SETUP 

# I will follow the procedure as follows 
# Python + FastAPI + Postgresql(Pgadmin) + Pytest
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

# Everything was succesfull and my redme file anf gitignore where now appearing on my Github repository 

# TASK 1 DATABASE
--- I then created 3 files under db which is schema.sql , seed.sql   , and queries.sql 

# schema.sql

--- Created 3 tables including customers , transfers and recipients 
# Reasons why i used the data types in the tables 

--- BIGINT GENERATED ALWAYS AS IDENTITY is the modern Postgres way to auto-number rows (preferred over SERIAL) rather than using 
--- NUMERIC(12,2) is exact decimal storage. FLOAT stores approximations, so 0.1 + 0.2 can become 0.30000000000000004, which is unacceptable for money.
--- TIMESTAMPTZ stores time with timezone, so "older than 1 hour" is correct regardless of server location.
--- CHECK on status and amount means that even if the API has a bug, the database refuses bad data. This is called defence in depth.
--- CHECK (total = amount + fee) stops inconsistent money rows.
--- NB -- The composite foreign key is the strongest part of this schema. UNIQUE (id, customer_id) on recipients lets transfers reference the pair, so the database itself guarantees a transfer can never use someone else's recipient.
--- Indexes speed up the "customer's transfers, newest first" endpoint and the status filter.
 TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    -- lets transfers prove "this recipient belongs to this customer"

# seed.sql
# Reasons 

--- Dates are relative to NOW(), so the PENDING-older-than-1-hour query always returns rows, whenever the reviewers run it.
--- The data has deliberate test cases as with one customer with no transfers, one PENDING transfer only 30 minutes old (it must be excluded from query a), all four statuses, two old transfers from previous months (to prove query b filters by month), and fees that match your fee rules (the 10 and 50 amounts show the minimum fee kicking in).
--- The data was made up using random names 

# queries.sql
# Reasons 

--- (a) Three-way JOIN to get both names. NOW() - INTERVAL '1 hour' is "one hour ago", so created_at < that means older than an hour.
--- (b) DATE_TRUNC('month', NOW()) gives the first moment of this month. Using >= start and < next month's start is the correct range pattern (it avoids edge-case bugs at month end). GROUP BY plus SUM aggregates per customer, and ORDER BY ... DESC puts the highest first. The brief doesn't say which statuses count, so I made an assumption.
(c) NOT EXISTS finds customers with no matching transfer. It's safe and clear, and it's the standard alternative to LEFT JOIN ... IS NULL.

Expected results: (a) transfers 2, 6 and 9, (b) Rutendo 1500.00 / 45.00, Eddie 475.00 / 14.25, Kelvin 60.00 / 4.00, (c) Naomi Dube.




## Assumptions
--- I assumed that FAILED and CANCELLED transfers are excluded because no money moved.--
--- Query (b) excludes FAILED and CANCELLED transfers, since no money moved.

# TROUBLESHOOTING 

--- My docker desktop had a problem with visualization supoort that did not detected 
--- Did some troubleshooting and managed to get it running 


## How to start




## How to run tests

## What I didn't finish

## What I'd do next
## Where I focused and why
(fill in later)