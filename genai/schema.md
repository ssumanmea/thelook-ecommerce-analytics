# Schema given to the model

All tables are in BigQuery dataset `{marts}`. Use standard BigQuery SQL and fully
qualified table names like `{marts}.fct_orders`.

## fct_orders (one row per order)
order_id, user_id, order_status ('processing','shipped','complete','cancelled','returned'),
ordered_at (timestamp), order_date (date), shipped_at, delivered_at, returned_at,
item_count, item_lines, gross_merchandise_value, net_revenue, net_cost, gross_margin,
is_valid_order (bool, status != 'cancelled'), days_to_deliver (float),
customer_order_number (1 = customer's first order, cancelled orders included),
previous_order_at, is_first_order (bool), days_since_previous_order (int)

## fct_order_items (one row per order item)
order_item_id, order_id, user_id, product_id, item_status (same values as order_status),
category, department ('Men','Women'), brand, ordered_at, order_date, sale_price,
unit_cost, retail_price, discount_rate, is_revenue_item (bool, not cancelled or returned),
net_revenue, net_cost, gross_margin

## fct_sessions (one row per website session)
session_id, user_id (null if anonymous), is_known_user, session_started_at,
session_ended_at, session_date, session_duration_seconds, event_count,
traffic_source, browser, reached_product, reached_cart, reached_purchase (bools)

## dim_customers (one row per customer)
user_id, age, age_band ('1. under 25','2. 25-34','3. 35-49','4. 50+'), gender, city,
state, country, acquisition_channel, signed_up_at, signup_date, signup_month,
lifetime_orders (valid orders), lifetime_net_revenue, lifetime_gross_margin,
first_order_at, last_order_at, first_order_month, is_repeat_customer (2+ valid orders)

## dim_products (one row per product)
product_id, product_name, brand, category, department, sku, distribution_center_id,
unit_cost, retail_price, list_margin, list_margin_pct,
price_band ('1. under $25','2. $25-50','3. $50-100','4. $100+')

## Metric rules
- Net revenue = sale price of items not cancelled or returned (already in net_revenue).
- Gross margin % = sum(gross_margin) / sum(net_revenue). Never average percentages.
