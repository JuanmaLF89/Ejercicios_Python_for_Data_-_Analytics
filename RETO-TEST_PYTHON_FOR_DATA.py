# =======================
# EJERCICIO 1
# =======================

#Conectar a la base de datos Northwind para poder ejecutar las queries requeridas:

import psycopg2
import pandas as pd

# Visualización de datos
import matplotlib.pyplot as plt
import seaborn as sns


conn = psycopg2.connect(
    host="localhost",
    database="northwind",
    user="postgres",
    password="205572",
    port=5432
)

def query(sql):
    return pd.read_sql(sql, conn)

# =======================
# EJERCICIO 2
# =======================
#Mostrar información básica de la BBDD realizando una serie de Queries:

# ========================
# EJERCICIO 2.1
# ========================
# Mostrar el número de empleados que tenemos contratados en la compañía, y los datos requeridos de cada empleado:

df = query("""
SELECT employee_id,
       first_name,
       last_name,
       city,
       country
FROM employees
""")

print(df)


# =======================
# EJERCICIO 2.2
# =======================
# Mostrar el número de productos que tenemos, incluidos el id del producto, id del proveedor, nombre del producto, precio por unidad, unidades en stock, unidades pedidas al proveedor y productos descontinuados.
df = query("""
SELECT product_id,
       supplier_id,
       product_name,
       unit_price,
       units_in_stock,
       units_on_order,
       discontinued
FROM products
""")

print(df)

# =======================
# EJERCICIO 2.3
# =======================
# Mostrar los productos descontinuados, el nombre del producto, y cantidad que nos queda en stock. (El atributo Discontinued es un booleano: si es igual a 1 el producto ha sido descontinuado).
df = query("""
SELECT product_name,
       units_in_stock
FROM products
WHERE discontinued = 1
""")

print(df)

# =======================
# EJERCICIO 2.4
# =======================
# Mostrar los proveedores que tenemos, indicando el id de la compañia, el nombre de la compañía, la ciudad y el país.
df = query("""
SELECT supplier_id,
       company_name,
       city,
       country
FROM suppliers
""")

print(df)

# =======================
# EJERCICIO 2.5
# =======================
# Mostrar los pedidos que hemos tenido, indicando el número de pedido, id del cliente,id del transportista, dia del pedido, día requerido de llegada y día de llegada real.
df = query("""
SELECT order_id,
       customer_id,
       ship_via,
       order_date,
       required_date,
       shipped_date
FROM orders
""")

print(df)

# =======================
# EJERCICIO 2.6
# =======================
# Mostrar el total de pedidos que hemos tenido.
df = query("""
SELECT COUNT(*) AS total_pedidos
FROM orders
""")

print(df)

# =======================
# EJERCICIO 2.7
# =======================
# Mostrar el número de clientes que tenemos, indicando el id del cliente, el nombre de la compañía, la ciudad y el país.
df = query("""
SELECT customer_id,
       company_name,
       city,
       country
FROM customers
""")

print(df)

# =======================
# EJERCICIO 2.8
# =======================
# Mostrar con qué empresas de transporte trabajamos, indicando el id del transportista y el nombre de la compañía.
df = query("""
SELECT shipper_id,
       company_name
FROM shippers
""")

print(df)

# =======================
# EJERCICIO 2.9
# =======================
# Defínir como son las relaciones de reporte de resultados entre los empleados.
df = query("""
SELECT employee_id,
        first_name,
        last_name,
        reports_to
FROM employees
""")

print(df)

# =======================
# EJERCICIO 3
# =======================
# crear un par de DataFrames uno con la información de las tablas de pedidos y clientes y otro con la información de productos, proveedores y detalles de los pedidos para poder hacer un estudio de la evolución de nuestra empresa y qué cosas podemos mejorar de esta.

# =======================
# EJERCICIO 3.1
# =======================

df_pedidos_clientes = query("""
SELECT 
    o.order_id,
    o.order_date,
    o.required_date,
    o.shipped_date,
    o.ship_via,
    o.customer_id,
    c.company_name,
    c.city,
    c.country
FROM orders o
JOIN customers c
    ON o.customer_id = c.customer_id;
""")

df_productos_proveedores = query("""
SELECT
    p.product_id,
    p.product_name,
    p.units_in_stock,
    p.units_on_order,
    p.reorder_level,
    p.discontinued,
    s.company_name AS supplier_name,
    s.country AS supplier_country,
    od.order_id,
    od.unit_price,
    od.quantity,
    od.discount
FROM products p
JOIN suppliers s
    ON p.supplier_id = s.supplier_id
JOIN order_details od
    ON p.product_id = od.product_id;
""")



# Mostrar un estudio de la evolución de los pedidos realizados a lo largo del tiempo, realizando primero una query necesaria para obtener los meses, años y pedididos realizados cada mes. A continuación, crear una linea temporal para ver la evolución de los pedidos a lo largo del tiempo.
df_pedidos_clientes['order_date'] = pd.to_datetime(df_pedidos_clientes['order_date'])
df_pedidos_clientes['month_year'] = df_pedidos_clientes['order_date'].dt.to_period('M')
df_pedidos_clientes['month_year'] = df_pedidos_clientes['month_year'].astype(str)
pedidos_por_mes = df_pedidos_clientes.groupby('month_year').size().reset_index(name='total_pedidos')
plt.figure(figsize=(12, 6))
sns.lineplot(data=pedidos_por_mes, x='month_year', y='total_pedidos')
plt.xticks(rotation=45)
plt.title('Evolución de Pedidos a lo largo del tiempo')
plt.xlabel('Mes-Año')
plt.ylabel('Número de Pedidos')
plt.show()

# =======================
# EJERCICIO 3.2
# =======================
# Investigar cuáles son los países donde tenemos más ventas (País origen de la compañía). No es necesario realizar una query para obtener el DataFrame.
continentes = {
    'Europe': ['Austria', 'Belgium', 'Denmark', 'Finland', 'France', 'Germany', 'Ireland', 'Italy', 'Norway', 'Poland', 'Portugal', 'Spain', 'Sweden', 'Switzerland', 'UK'],
    'America': ['Argentina', 'Brazil', 'Canada', 'Mexico', 'USA', 'Venezuela']
}
def asignar_continente(pais):
    for continente, paises in continentes.items():
        if pais in paises:
            return continente
    return 'Otro'

df_pedidos_clientes['continente'] = df_pedidos_clientes['country'].apply(asignar_continente)
pedidos_por_continente = df_pedidos_clientes.groupby('continente').size().reset_index(name='total_pedidos')
plt.figure(figsize=(8, 6))
sns.barplot(data=pedidos_por_continente, x='continente', y='total_pedidos')
plt.title('Distribución de Pedidos por Continente')
plt.xlabel('Continente')
plt.ylabel('Número de Pedidos')
plt.show()

# =======================
# EJERCICIO 3.3
# =======================
#  Sabemos que algunos pedidos han llegado con retraso, además hay pedidos que no ha sido registrada su llegada. Investiga si la compañía de transporte está relacionada con ello o no. Realiza un boxplot para ver la diferencia de rango intercuartílico.
df_pedidos_clientes['shipped_date'] = pd.to_datetime(df_pedidos_clientes['shipped_date'], errors='coerce')
df_pedidos_clientes['required_date'] = pd.to_datetime(df_pedidos_clientes['required_date'], errors='coerce')

df_pedidos_clientes['retraso'] = (df_pedidos_clientes['shipped_date'] - df_pedidos_clientes['required_date']).dt.days
plt.figure(figsize=(10, 6))
sns.violinplot(data=df_pedidos_clientes, x='ship_via', y='retraso')
plt.title('Retraso en la entrega por compañía de transporte')
plt.xlabel('ID de Compañía de Transporte')
plt.ylabel('Retraso en días')
plt.show()

# =======================
# EJERCICIO 3.4
# =======================
# Hay bastante diferencia entre el precio pagado en cada pedido. Averigüa la distribución media del precio del pedido por país de procedencia del cliente. 
# Realiza la visualización que creas más conveniente para sacar conclusiones
df_productos_proveedores['total_price'] = df_productos_proveedores['unit_price'] * df_productos_proveedores['quantity'] * (1 - df_productos_proveedores['discount'])
precio_medio_por_pais = df_productos_proveedores.groupby('supplier_country')['total_price'].mean().reset_index()
plt.figure(figsize=(12, 6))
sns.barplot(data=precio_medio_por_pais, x='supplier_country', y='total_price')
plt.title('Precio Medio del Pedido por País de Procedencia del Cliente')
plt.xlabel('País de Procedencia del Cliente')
plt.ylabel('Precio Medio del Pedido')
plt.xticks(rotation=45)
plt.show()




# =======================
# EJERCICIO 3.5
# =======================
#Investiga si existen clientes que no hayan pedido nunca. ¿Qué porcentaje de clientes no tienen pedidos registrados?
clientes_con_pedidos = df_pedidos_clientes['customer_id'].nunique()
total_clientes = df_pedidos_clientes['customer_id'].nunique()
porcentaje_sin_pedidos = (1 - clientes_con_pedidos / total_clientes) * 100
print(f"Porcentaje de clientes sin pedidos registrados: {porcentaje_sin_pedidos:.2f}%")



# =======================
# EJERCICIO 3.6
# =======================
# Estudia los productos más demandados e investiga cuáles corre prisa hacer reestock Los que quedan 20 o menos y no hay unidades pedidas). Realiza la visualización que creas más conveniente para sacar conclusiones.
# Filtrar productos críticos
# Calcular demanda total por producto
# Filtrar productos críticos
criticos = df_productos_proveedores[
    (df_productos_proveedores['units_in_stock'] <= 20) &
    (df_productos_proveedores['units_on_order'] == 0)
]

# Calcular demanda total por producto
demanda = criticos.groupby('product_name')['quantity'].sum().reset_index()

# Ordenar por demanda
demanda = demanda.sort_values('quantity', ascending=False)

plt.figure(figsize=(14, 6))
sns.barplot(data=demanda, x='product_name', y='quantity', hue='product_name', palette='Reds_r', legend=False)
plt.title('Productos Críticos Ordenados por Demanda')
plt.xlabel('Producto')
plt.ylabel('Unidades Vendidas (Demanda)')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.show()

# =======================
# EJERCICIO 4
# =======================
# Responder a una serie de peticiones solicitadas por el jefe sobre la BBDD.

# =======================
# EJERCICIO 4.1
# =======================
# Saber cuando fué la última vez que se pidió un producto de cada categoría.
df_ultima_vez = query("""
SELECT c.category_name,
       MAX(o.order_date) AS ultima_fecha_pedido
FROM categories c
JOIN products p
    ON c.category_id = p.category_id
JOIN order_details od
    ON p.product_id = od.product_id
JOIN orders o
    ON od.order_id = o.order_id
GROUP BY c.category_name
""")

print(df_ultima_vez)

# =======================
# EJERCICIO 4.2
# =======================
# Saber si existe algún producto que nunca se haya vendido por su precio original.
df_productos_no_precio_original = query("""
SELECT p.product_name
FROM products p
JOIN order_details od
    ON p.product_id = od.product_id
GROUP BY p.product_name
HAVING SUM(CASE WHEN od.discount = 0 THEN 1 ELSE 0 END) = 0;
""")

if df_productos_no_precio_original.empty:
    print("No hay productos que nunca se hayan vendido por su precio original.")
else:
    print("Productos que nunca se vendieron por su precio original:")
    print(df_productos_no_precio_original)


# =======================
# EJERCICIO 4.3
# =======================
#  tener toda la información necesaria para poder identificar un tipo de producto. En concreto, tienen especial interés por los productos con categoría "Confections". Devuelve el ID del producto, el nombre del producto y su ID de categoría.
df_confections = query("""
SELECT product_id,
       product_name,
       category_id
FROM products
WHERE category_id = (
    SELECT category_id
    FROM categories
    WHERE category_name = 'Confections'
);
""")

print(df_confections)

# =======================
# EJERCICIO 4.4
# =======================
# saber si existe algún proveedor del que pueda prescindir ya que todos los productos que tiene se encuentran descontinuados.
df_proveedores_descontinuados = query("""
SELECT s.supplier_id,
       s.company_name
FROM suppliers s
JOIN products p
    ON s.supplier_id = p.supplier_id
WHERE p.discontinued = 0
GROUP BY s.supplier_id, s.company_name
HAVING COUNT(p.product_id) = 0;
""")

if df_proveedores_descontinuados.empty:
    print("No hay proveedores de los que se pueda prescindir.")
else:
    print("Proveedores de los que se pueda prescindir:")
    print(df_proveedores_descontinuados)
    

# =======================
# EJERCICIO 4.5
# =======================
# Extraer los clientes que compraron mas de 30 articulos "Chai" en un único pedido.
df_clientes_chai = query("""
SELECT c.customer_id,
       c.company_name,
       od.quantity
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN order_details od
    ON o.order_id = od.order_id
JOIN products p
    ON od.product_id = p.product_id
WHERE p.product_name = 'Chai'
GROUP BY c.customer_id, c.company_name, od.quantity
HAVING SUM(od.quantity) > 30;
""")

if df_clientes_chai.empty:
    print("No hay clientes que hayan comprado más de 30 artículos 'Chai' en un único pedido.")
else:
    print("Clientes que compraron más de 30 artículos 'Chai' en un único pedido:")
    print(df_clientes_chai)

# =======================
# EJERCICIO 4.6
# =======================
# Clientes cuya suma total de carga de los pedidos sea mayor de 1000.
df_clientes_carga = query("""
SELECT c.customer_id,
       c.company_name,
       SUM(od.unit_price * od.quantity * (1 - od.discount)) AS total_carga
FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN order_details od
    ON o.order_id = od.order_id
GROUP BY c.customer_id, c.company_name
HAVING SUM(od.unit_price * od.quantity * (1 - od.discount)) > 1000;
""")

if df_clientes_carga.empty:
    print("No hay clientes cuya suma total de carga de los pedidos sea mayor de 1000.")
else:
    print("Clientes cuya suma total de carga de los pedidos sea mayor de 1000:")
    print(df_clientes_carga)

# =======================
# EJERCICIO 4.7
# =======================
# Recursos humanos pide seleccionar los nombres de las ciudades con 5 o más empleados de cara a estudiar la apertura de nuevas oficinas.
df_ciudades_empleados = query("""
SELECT city,
       COUNT(employee_id) AS num_empleados
FROM employees
GROUP BY city
HAVING COUNT(employee_id) >= 5;
""")

print(df_ciudades_empleados)