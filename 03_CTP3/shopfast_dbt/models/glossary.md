{% docs gross_revenue %}
**Gross revenue (EUR)** — total amount paid by the customer for an order, VAT included, shipping included, before refunds.
Owner: Head of Sales · Steward: Karim Benali · Status: approved (2026-11-10)
{% enddocs %}

{% docs net_revenue %}
**Net revenue (EUR)** = gross revenue − refunds, **excluding VAT** (÷ 1.20). Shipping fees stay in. This is the official
company figure used in the board report and the annual accounts, because VAT collected on behalf of the state is not
ShopFast's revenue.
Example: €120 paid, no refund → net revenue = 120 / 1.20 = **€100**.
Sales still needs a VAT-included, pre-refund number to calculate commissions: that is `gross_revenue`, a separate term —
do not read VAT back into `net_revenue`.
Owner: Paul Girard (Head of Finance) · Steward: Karim Benali · Status: approved (2026-11-25)
{% enddocs %}

{% docs active_customer %}
**Active customer** = a customer account with at least one **non-cancelled** order in the **last 12 months** (rolling
from today). This is the official, company-wide definition: it is the one used in the board report and the annual
accounts, where a stable, audit-friendly definition matters more than a short marketing window, and investors expect
year-over-year comparability.
Formula: `count(orders where status != 'cancelled' and order_date >= today - interval 12 months) >= 1`.
Example: a customer whose last non-cancelled order was 8 months ago → active. One whose last non-cancelled order was
14 months ago → not active.
Sales still gets its shorter, campaign-targeting view through a **separate** term, `recently_active_customer_6m`
(6 months, any order status) — one term, one definition; a different business need gets a different, explicitly named
term instead of silently redefining this one.
Owner: Paul Girard (Head of Finance) · Steward: Karim Benali · Status: approved (2026-11-25)
{% enddocs %}

{% docs recently_active_customer_6m %}
**Recently active customer (6 months)** = a customer account with at least one order (**any status**, including
cancelled) in the **last 6 months**. Used only by the Sales team to size campaign audiences for seasonal collections;
not used in financial or board reporting. Do not confuse with `active_customer` (the official, 12-month, non-cancelled
definition).
Formula: `count(orders where order_date >= today - interval 6 months) >= 1`.
Example: a customer with one cancelled order 3 months ago → recently active (Sales view), but not `active_customer`
(Finance view).
Owner: Sara Martin (Head of Sales) · Steward: Karim Benali · Status: approved (2026-11-25)
{% enddocs %}

{% docs churned_customer %}
**Churned customer** = a customer who placed at least one non-cancelled order in the past (`lifetime_orders >= 1`) but
has had **no** non-cancelled order in the **last 12 months** — i.e. was once an `active_customer` and no longer is.
A customer who never ordered is not "churned", just inactive from day one.
Formula: `lifetime_orders >= 1 and (last_order_date is null or last_order_date < today - interval 12 months)`.
Example: signed up and ordered twice, last order 15 months ago → churned. Signed up, never ordered → not churned.
Feeds the churn-prediction ML model.
Owner: Sara Martin (Head of Sales) · Steward: Karim Benali · Status: approved (2026-11-25)
{% enddocs %}

{% docs customer %}
**Customer** = one row of `stg_customers`, identified by `customer_id`. One real person may hold more than one
customer account (see the duplicate-account rate measured in CTP 2); "customer" here means the account, not
necessarily a unique human being.
Owner: Sara Martin (Head of Sales) · Steward: Karim Benali · Status: approved (2026-11-25)
{% enddocs %}

{% docs order %}
**Order** = one row of `stg_orders`, identified by `order_id`: a single purchase transaction placed through one of
three channels (web, mobile app, marketplace), that moves through the lifecycle pending → shipped → delivered, or
is cancelled or returned.
Owner: Sara Martin (Head of Sales) · Steward: Karim Benali · Status: approved (2026-11-25)
{% enddocs %}
