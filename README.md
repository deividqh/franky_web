# F_r_a_n_k_y

Clase de Python para organizar datos en una cuadrícula de celdas y mostrarlos en la terminal con un formato legible.

Franky permite colocar valores, listas o matrices usando coordenadas como `A:0`, consultar los datos y presentar el resultado con cabecera, cuerpo, pie y distintos estilos de marco. Puede resultar útil para crear resúmenes, inventarios, menús, informes rápidos o cualquier salida tabular en una aplicación de consola.

Repositorio: [github.com/deividqh/F_r_a_n_k_y](https://github.com/deividqh/F_r_a_n_k_y)

## Qué puedes hacer con Franky

- Crear una cuadrícula indicando sus filas y columnas.
- Insertar un valor, una lista horizontal o vertical, o una matriz completa.
- Consultar una celda, una fila, una columna o todos los valores.
- Imprimir los datos con anchos de columna automáticos, fijos o personalizados.
- Añadir una cabecera y un pie opcionales.
- Mostrar referencias de filas y columnas con el modo Excel.
- Crear rangos con nombre para trabajar con una zona concreta de la cuadrícula.
- Cambiar los caracteres, el margen y el espaciado del marco.

Las filas empiezan en `0` y las columnas se identifican con letras. Por ejemplo, `A:0` es la primera celda y `C:2` es la celda de la tercera columna y la tercera fila.

## Requisitos

- Python 3.12 o posterior.
- [`colorama`](https://pypi.org/project/colorama/)
- [`pyfiglet`](https://pypi.org/project/pyfiglet/)

Instala las dependencias con:

```bash
python -m pip install colorama pyfiglet
```

## Instalación

Clona el repositorio:

```bash
git clone https://github.com/deividqh/F_r_a_n_k_y.git
cd F_r_a_n_k_y
```

Para usar la clase en otro proyecto solo necesitas copiar `Franky.py` e instalar sus dos dependencias. Los demás archivos del repositorio pertenecen a la demostración interactiva.

## Ejemplo rápido

Este ejemplo crea un pequeño inventario, inserta una matriz y la imprime:

```python
from Franky import F_r_a_n_k_y


franky = F_r_a_n_k_y(
    dimension="3x3",          # filas x columnas
    head_datapush="Inventario",
    pie_datapush="Fin",
    pad_x=2,
)

datos = [
    ["Producto", "Stock", "Precio"],
    ["Teclado", 8, 24.90],
    ["Ratón", 15, 12.50],
]

franky.push(data_push=datos, celda_inicio="A:0")

# Usa un marco compatible con cualquier terminal.
franky.style("default")
franky.imprimir(sp_between=1)
```

Salida aproximada:

```text
+++++++++++++++++++++++++++++
|  Inventario                |
+++++++++++++++++++++++++++++
|  Producto Stock Precio     |
|  Teclado  8     24.9       |
|  Ratón    15    12.5       |
+++++++++++++++++++++++++++++
|  Fin                       |
+++++++++++++++++++++++++++++
```

## Uso básico

### Crear una cuadrícula

El argumento `dimension` utiliza el formato `"filasxcolumnas"`:

```python
from Franky import F_r_a_n_k_y


franky = F_r_a_n_k_y(dimension="5x4")
```

La cabecera y el pie son opcionales:

```python
franky = F_r_a_n_k_y(
    dimension="5x4",
    head_datapush="Resumen de ventas",
    pie_datapush="Datos actualizados",
)
```

### Insertar datos

Un solo valor:

```python
franky.push(data_push="Pendiente", celda_inicio="B:1")
```

Una lista en horizontal:

```python
franky.push(
    data_push=["Nombre", "Estado", "Total"],
    celda_inicio="A:0",
    eje="X",
)
```

Una lista en vertical:

```python
franky.push(
    data_push=["Ana", "Luis", "Marta"],
    celda_inicio="A:1",
    eje="Y",
)
```

Una matriz conserva su distribución de filas y columnas:

```python
franky.push(
    data_push=[
        ["Ana", "Completado", 120],
        ["Luis", "Pendiente", 75],
    ],
    celda_inicio="A:1",
)
```

Los datos deben caber dentro de la dimensión elegida. `push()` devuelve `True` cuando puede insertarlos y `None` o `False` cuando la operación no es válida.

### Consultar datos

Por defecto, `getting()` devuelve objetos `Celda`. Usa `b_valor=True` cuando solo necesites sus valores.

```python
# Valor de una celda.
estado = franky.getting(celda="B:1", b_valor=True)

# También puedes indicar fila y columna numéricas.
estado = franky.getting(fila=1, columna=1, b_valor=True)

# Una sola fila.
fila = franky.getting(fila=1, fila_to=1, b_valor=True)

# Varias columnas.
columnas = franky.getting(columna=0, columna_to=2, b_valor=True)

# Matriz completa de valores.
matriz = franky.get_values()
```

Los índices numéricos también empiezan en `0`: la columna `0` corresponde a `A`, la `1` a `B`, etc.

### Imprimir

```python
# Ancho automático para cada columna.
franky.imprimir()

# Dos espacios entre columnas.
franky.imprimir(sp_between=2)

# El mismo ancho para todas las columnas.
franky.imprimir(ancho_columna=12, sp_between=1)

# Un ancho distinto para cada columna.
franky.imprimir(lista=[18, 12, 8], sp_between=1)
```

Estilos incluidos:

```python
franky.style("default")
franky.style("unicode")
franky.style("doble")
franky.style("vacio")
franky.style("moderno")
franky.style("elegante")
franky.style("franky")
```

Si una terminal no muestra correctamente los caracteres Unicode, utiliza `franky.style("default")`.

### Mostrar coordenadas

El modo Excel añade las letras de las columnas y los números de las filas para facilitar la localización de cada celda:

```python
franky.set_excel(True)
franky.imprimir()
```

### Trabajar con rangos

Un rango es una zona rectangular con nombre. Puede definirse con una dimensión o con su celda final:

```python
rango = franky.crear_rango(
    nombre="ventas",
    celda_inicio="A:1",
    dimension="2x3",
)

print(rango.get_values())
```

Después de modificar la cuadrícula, actualiza el rango con `pull()`:

```python
franky.push(data_push=150, celda_inicio="C:1")
franky.pull("ventas")

print(rango.get_values())
```

También puedes buscarlo o eliminarlo de la colección:

```python
rango = franky.buscar_rango(nombre_rango="ventas")
franky.delete_rango("ventas")
```

## Archivos del repositorio

### Clase reutilizable

- `Franky.py`: contiene `F_r_a_n_k_y` y las clases internas que necesita para gestionar celdas, rangos, datos e impresión. Es el único archivo del repositorio que necesitas copiar para usar Franky en otro proyecto.

### Demostración y pruebas manuales

- `over_main_Franky.py`: inicia un menú interactivo para probar las funciones de Franky desde la terminal.
- `Sdata.py`: recoge y valida los datos introducidos en ese menú.
- `classIndeX/classXindeX.py`: implementa la navegación del menú interactivo.
- `classIndeX/__init__.py`: convierte `classIndeX` en un paquete de Python.

Estos archivos ayudan a explorar y probar la clase, pero no son necesarios para importarla y usarla directamente.

Para abrir la demostración:

```bash
python over_main_Franky.py
```

## Autor

David Quesada Heredia — davidquesadaheredia@gmail.com
