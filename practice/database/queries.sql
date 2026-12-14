-- 1. calculate total stock value per supplier

select s.id, s.name as supplier_name,
sum(p.unit_price * p.quantity) as total_stock_value
from suppliers s
join products p on s.id = p.supplier_id
group by s.id, s.name
order by total_stock_value desc;

-- 2. products below reorder level

select id, sku, name, quantity, reorder_level
from products
where quantity < reorder_level;


-- 3. top 5 products by quantity ordered

select p.id, p.name,
sum(oi.quantity) as total_quantity_ordered
from products p
join order_items oi on p.id = oi.product_id
group by p.id, p.name
order by total_quantity_ordered desc
limit 5;


-- 4. orders with their item count

select o.id, o.customer_name, o.status,
count(oi.id) as item_count
from orders o
left join order_items oi on o.id = oi.order_id
group by o.id, o.customer_name, o.status
order by o.id;


-- 5. stock movement history of one product

select sm.id, p.name as product_name, sm.quantity_change, 
sm.reason, u.name as updated_by, sm.created_at
from stock_movements sm
join products p on sm.product_id = p.id
join users u on sm.created_by = u.id
where p.id = 1
order by sm.created_at desc;


-- 6. total products supplied by each supplier

select s.id, s.name as supplier_name, count(p.id) as total_products
from suppliers s
left join products p
on s.id = p.supplier_id
group by s.id, s.name
order by total_products desc;

-- 7. total revenue from completed orders

select sum(total) as total_revenue
from orders
where status = 'completed';


-- 8. total quantity of stock available

select sum(quantity) as total_stock_quantity
from products;


-- 9. number of orders created by each user

select u.id, u.name, count(o.id) as total_orders
from users u
left join orders o
on u.id = o.created_by
group by u.id, u.name
order by total_orders desc;



-- 10. products with their supplier details

select p.id, p.sku, p.name as product_name,
s.name as supplier_name,
p.unit_price, p.quantity
from products p join suppliers s 
on p.supplier_id = s.id
order by p.name;