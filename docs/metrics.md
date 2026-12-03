# Metric definitions

Every number on the dashboard, in the model and in the memo uses these rules.
If a rule changes, change it here and in the dbt model named next to it, in the same commit.

| Metric | Definition | Where it's built |
|---|---|---|
| **Gross merchandise value (GMV)** | Sum of `sale_price` for every item ordered, including cancelled and returned items. | `fct_orders.gross_merchandise_value` |
| **Net revenue** | Sum of `sale_price` for items whose status is **not** `cancelled` or `returned`. | `int_order_items__enriched.net_revenue` |
| **Gross margin** | Net revenue minus the unit cost of those same items. | `int_order_items__enriched.gross_margin` |
| **Gross margin %** | Gross margin ÷ net revenue. Calculate it at the level you report (never average percentages). | dashboard |
| **Discount rate** | (retail price − sale price) ÷ retail price, per item. | `fct_order_items.discount_rate` |
| **Valid order** | An order whose status is not `cancelled`. Returned orders still count as orders placed. | `fct_orders.is_valid_order` |
| **Repeat customer** | A customer with 2 or more valid orders. | `dim_customers.is_repeat_customer` |
| **Session** | All website events sharing one `session_id`. | `fct_sessions` |
| **Funnel conversion** | Share of sessions that reached a step: product page, cart, purchase. | `fct_sessions.reached_*` |

## Known judgment calls

- Returned orders count toward `lifetime_orders` but contribute $0 net revenue.
  A customer who ordered twice and returned both is a "repeat customer" with no revenue.
  The repeat-purchase model uses the same definition for its target.
- `customer_order_number` in `fct_orders` counts cancelled orders too.
- theLook is synthetic, so none of these numbers describe a real business.
