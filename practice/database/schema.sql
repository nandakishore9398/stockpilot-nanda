create table users ( 
    id int generated always as identity primary key , 
    name  varchar(100) not null ,
    email varchar(255) unique not null ,
    password_hash varchar(255) not null ,
    role varchar(20) not null 

);

create table login_otps (
id int generated always as identity primary key ,
user_id int not null references users(id),
otp_hash varchar(255) not null ,
expires_at timestamp not null ,
attempts int not null default 0 check (attempts >= 0),
used boolean not null default false 

);

create table suppliers ( 
    id int generated always as identity primary key ,
    name varchar(100) not null ,
    phone varchar(20) ,
    email varchar(255) unique 
);

create table products (
    id int generated  always as identity primary key ,
    sku varchar(50) unique not null ,
    name varchar(150) not null ,
    supplier_id int references suppliers(id) ,
    unit_price numeric(12,2) not null ,
    quantity int check (quantity >= 0),
    reorder_level int not null default 0 check (reorder_level >= 0)

);

create table stock_movements(
    id int generated always as identity primary key , 
    product_id int  not null references products(id) ,
    quantity_change int not null ,
    reason varchar(255) not null ,
    created_by int  not null  references users(id),
    created_at timestamp not null default current_timestamp
);

create table orders (
    id int generated always as identity primary key,
    customer_name varchar(255) not null ,
    status varchar(30) not null default 'pending' ,
    total numeric(12,2) not null default 0 check( total >= 0 ),
    created_by int not null references users(id) ,
    created_at timestamp not null default current_timestamp

);

create table order_items ( 

    id int generated always as identity primary key , 
    order_id int not null references orders(id) ,
    product_id int not null references products(id) ,
    quantity int not null check(quantity >= 0),
    price numeric (12,2) not null check(price >= 0)

);