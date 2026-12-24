# P4-T23 — Performance Optimization Report

## 1. Optimization Deliverables

| Requirement | Implementation | Status |
|---|---|---|
| Atomic stock decrement | Conditional SQL UPDATE | Completed |
| Prevent overselling | Database condition checks available quantity | Verified |
| Order transaction | Order, items, and stock movements committed together | Verified |
| Rollback on failure | Transaction rollback on exceptions | Verified |
| SKU index | Unique B-tree index on `products.sku` | Verified |
| Bulk order-item insertion | SQLAlchemy bulk INSERT | Implemented |
| Performance measurements | Legacy vs atomic benchmark | Completed |

## 2. Atomic Stock Update

The stock decrement uses a conditional database update:

```sql
UPDATE products
SET quantity = quantity - :quantity
WHERE id = :product_id
  AND quantity >= :quantity;
```

The operation succeeds only when the product has sufficient stock.

The application checks the affected row count:
- One affected row: stock successfully decremented.
- Zero affected rows: product missing or insufficient stock.

The application distinguishes missing products from insufficient stock and returns the corresponding error.

## 3. Transaction Integrity

Order creation performs these operations within one database transaction:

1. Create and flush the order.
2. Decrement product stock atomically.
3. Bulk insert order items.
4. Create corresponding stock movements.
5. Commit once after all operations succeed.

If an operation fails, the transaction is rolled back.

### Integration test results

Test file: `backend/tests/integration/test_order_transactions.py`

| Test | Result |
|---|---|
| Successful order creation | Passed |
| Insufficient stock rollback | Passed |
| Missing product handling | Passed |
| Stock movement failure rollback | Passed |
| Concurrent orders cannot oversell | Passed |
| API returns HTTP 409 for insufficient stock | Passed |

**Result: 6/6 integration tests passed in 2.57 seconds.**

The concurrency test used separate PostgreSQL sessions and verified that only one of two competing orders could consume the available stock.

## 4. SKU Index Verification

Database: `stockpilot_p4_t23_test`

Verified index:

```sql
CREATE UNIQUE INDEX uq_products_sku
ON public.products USING btree (sku);
```

### EXPLAIN ANALYZE

Query:

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, sku, name
FROM products
WHERE sku = 'TST-1001';
```

Observed execution plan:

```text
Index Scan using uq_products_sku on products
  (cost=0.14..8.16 rows=1 width=440)
  (actual time=0.035..0.036 rows=1.00 loops=1)
  Index Cond: ((sku)::text = 'TST-1001'::text)
  Index Searches: 1
  Buffers: shared hit=2

Planning:
  Buffers: shared hit=45
Planning Time: 1.284 ms
Execution Time: 0.053 ms
```

**Result:** PostgreSQL used the unique SKU index for the lookup.

## 5. Stock Update Performance Benchmark

### Benchmark configuration

| Setting | Value |
|---|---:|
| Database | `stockpilot_p4_t23_test` |
| Iterations per round | 200 |
| Number of rounds | 5 |
| Total operations per method | 1,000 |
| Measurement | `time.perf_counter()` |
| Query counting | SQLAlchemy `before_cursor_execute` event |
| Transaction handling | Rollback after each operation |

### Results

| Metric | Legacy read + update | Atomic update |
|---|---:|---:|
| Total operations | 1,000 | 1,000 |
| SQL statements | 2,000 | 1,000 |
| Total elapsed time | 0.377236 s | 0.285816 s |
| Median round time | 0.071406 s | 0.059437 s |
| Average per operation | 0.3772 ms | 0.2858 ms |

### Observed improvement

- SQL statements reduced by 50%.
- Total elapsed time reduced by approximately 24.2%.
- Average operation time reduced by approximately 24.2%.

The atomic implementation performs the stock check and decrement in one SQL statement instead of a separate SELECT and UPDATE.

## 6. Performance Measurement Limitations

These measurements were collected locally against the isolated PostgreSQL test database.

They are useful for comparing the two implementations under the same benchmark conditions. They do not represent production throughput or guarantee identical improvements under concurrent production workloads.

The EXPLAIN ANALYZE result represents the tested SKU lookup and database state.

## 7. Final Verification

The following checks must be completed before marking P4-T23 fully complete:

- [ ] Full backend test suite passes.
- [ ] Python compilation succeeds.
- [ ] Git whitespace and patch checks pass.
- [ ] Final implementation changes are reviewed.
- [ ] This report is committed with the P4-T23 implementation.
