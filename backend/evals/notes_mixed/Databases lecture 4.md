# Databases lecture 4

- Transactions
    - all or nothing. If step 3 fails, steps 1 and 2 are undone
    - **ACID** = atomic, consistent, isolated, durable
        - durable: once it says saved, a power cut can't lose it
- Isolation levels
    - read committed: you only see finished work. Default in Postgres
    - serializable: as if they ran one by one. Safest, slowest
- Indexes
    - B-tree: good for = and < >
    - makes reads fast, writes slower, because the index has to change too
    - don't index a column with only 2 or 3 values

Exam is worth 40, assignments 35, project 25
Prof said the exam will NOT cover sharding
Assignment 2 due Feb 9 at noon, late = minus 10 per day
