from ast import literal_eval
from typing import Any, Callable

from .Franky import F_r_a_n_k_y, Rango


def crear_objeto() -> F_r_a_n_k_y:
    """Crea el tablero Franky usado durante toda la sesion web."""
    return F_r_a_n_k_y(
        dimension="8x10",
        head_datapush="Mensaje Head: opcional: str, lista o matriz",
        pie_datapush="Mensaje Pie: usa < para volver al menu",
        pad_x=5,
    )


def _entero(texto: str, permite_vacio: bool = False) -> int | None:
    """Convierte un texto en entero y explica el error sin lanzar excepciones."""
    texto = texto.strip()
    if permite_vacio and not texto:
        return None
    try:
        return int(texto)
    except ValueError:
        print(f"'{texto}' no es un numero entero valido.")
        return None


def _booleano(texto: str) -> bool | None:
    """Acepta las formas booleanas mas naturales para el usuario."""
    valor = texto.strip().lower()
    if valor in ("true", "1", "si", "sí", "s", "yes", "y"):
        return True
    if valor in ("false", "0", "no", "n"):
        return False
    print("Escribe True/False, si/no o 1/0.")
    return None


def _valor(texto: str) -> Any:
    """Interpreta tipos Python sencillos y conserva como texto lo demas."""
    texto = texto.strip()
    if not texto:
        return ""
    try:
        return literal_eval(texto)
    except (ValueError, SyntaxError):
        return texto


def _lista(texto: str, permite_vacio: bool = False) -> list[Any] | None:
    """Lee una lista Python o una sucesion sencilla separada por comas."""
    texto = texto.strip()
    if not texto and permite_vacio:
        return None
    try:
        valor = literal_eval(texto)
        if isinstance(valor, (list, tuple)):
            return list(valor)
    except (ValueError, SyntaxError):
        pass

    if texto and "[" not in texto and "]" not in texto:
        return [_valor(item) for item in texto.split(",")]

    print("Introduce una lista, por ejemplo [1, 2, 3] o 1, 2, 3.")
    return None


def _matriz(texto: str) -> list[list[Any]] | None:
    """Valida una matriz escrita como lista de listas."""
    try:
        valor = literal_eval(texto.strip())
    except (ValueError, SyntaxError):
        valor = None

    if isinstance(valor, list) and valor and all(isinstance(fila, list) for fila in valor):
        return valor

    print("Introduce una matriz como [[1, 2], [3, 4]].")
    return None


class AccionesByUser:
    """Acciones de Franky que el menu externo localiza por su nombre."""

    def __init__(self, franky: F_r_a_n_k_y, terminal: Any) -> None:
        # ■ El objeto y la terminal se guardan juntos para evitar variables globales.
        self.franky = franky
        self.terminal = terminal

    def _pedir(self, prompt: str, accion: Callable[[str], bool]) -> None:
        """Delega una pregunta sencilla en la terminal web."""
        self.terminal.ask_and_validate(prompt, accion)

    def _pasos(
        self,
        pasos: list[dict[str, Any]],
        al_terminar: Callable[[dict[str, str]], Any],
    ) -> None:
        """Delega una accion de varias preguntas en la terminal web."""
        self.terminal.ask_steps(pasos, al_terminar)

    @staticmethod
    def _valida_entero(texto: str) -> bool:
        return _entero(texto) is not None

    @staticmethod
    def _valida_entero_opcional(texto: str) -> bool:
        return not texto.strip() or _entero(texto) is not None

    @staticmethod
    def _valida_booleano(texto: str) -> bool:
        return _booleano(texto) is not None

    @staticmethod
    def _valida_lista(texto: str) -> bool:
        return _lista(texto) is not None

    @staticmethod
    def _valida_lista_opcional(texto: str) -> bool:
        return not texto.strip() or _lista(texto, permite_vacio=True) is not None

    @staticmethod
    def _valida_matriz(texto: str) -> bool:
        return _matriz(texto) is not None

    # ■ INFORMACION Y CREACION
    def info_TABLERO(self) -> None:
        print(
            "FRANKY representa un tablero formado por celdas.\n"
            "Permite crear e inicializar tableros, imprimirlos, consultar, "
            "insertar y borrar datos, y trabajar con rangos."
        )

    def info_begin(self) -> None:
        print(
            "COMO EMPEZAR\n"
            f"El tablero actual tiene dimension {self.franky.dimension}.\n"
            "Puedes crear un nuevo Tablero o Usar el que ya existe.\n"
            "Empieza Imprimiendo el tablero con cualquier accion de impresion. \n"
            "Luego Inserta datos en el Tablero\n"
            "Luego Vuelve a Imprimir y Juega con todas las Opciones que hay.\n"
            "Cada accion que necesita datos los solicita en esta misma terminal.\n"
            ""
        )


    def crear_tablero(self) -> None:
        pasos = [
            {"name": "filas", "prompt": "Numero de filas:", "validator": self._valida_entero},
            {"name": "columnas", "prompt": "Numero de columnas:", "validator": self._valida_entero},
            {"name": "pad", "prompt": "Pad derecho:", "validator": self._valida_entero},
            {"name": "head", "prompt": "Mensaje de cabecera (puede quedar vacio):", "strip": False},
            {"name": "pie", "prompt": "Mensaje del pie (puede quedar vacio):", "strip": False},
            {"name": "confirmar", "prompt": "¿Crear el tablero? (si/no):", "validator": self._valida_booleano},
        ]

        def completar(datos: dict[str, str]) -> None:
            if not _booleano(datos["confirmar"]):
                print("Creacion cancelada.")
                return
            self.franky = F_r_a_n_k_y(
                dimension=f"{int(datos['filas'])}x{int(datos['columnas'])}",
                head_datapush=datos["head"] or None,
                pie_datapush=datos["pie"] or None,
                pad_x=int(datos["pad"]),
            )
            print(f"Tablero Franky creado: {self.franky.dimension}.")

        self._pasos(pasos, completar)

    def iniciar_tablero(self) -> None:
        pasos = [
            {"name": "valor", "prompt": "Valor inicial para todas las celdas:", "strip": False},
            {"name": "confirmar", "prompt": "¿Inicializar el tablero? (si/no):", "validator": self._valida_booleano},
        ]

        def completar(datos: dict[str, str]) -> None:
            if not _booleano(datos["confirmar"]):
                print("Inicializacion cancelada.")
                return
            self.franky.iniciar(valor=_valor(datos["valor"]))
            print("Tablero inicializado.")

        self._pasos(pasos, completar)

    def mode_excel(self) -> None:
        def completar(texto: str) -> bool:
            valor = _booleano(texto)
            if valor is None:
                return False
            activo = self.franky.set_excel(b_excel=valor)
            print(f"Modo Excel {'activado' if activo else 'desactivado'}.")
            return True

        self._pedir("Modo Excel (True/False):", completar)

    # ■ IMPRESION
    def info_IMPRIMIR(self) -> None:
        print(
            "IMPRIMIR\n"
            "MAX ajusta cada columna al contenido; LITERAL usa ancho 0; "
            "FIXED usa un ancho comun; LISTA permite un ancho por columna."
        )

    def print_max(self) -> None:
        def completar(texto: str) -> bool:
            espacio = _entero(texto)
            if espacio is None:
                return False
            self.franky.imprimir(sp_between=espacio)
            return True

        self._pedir("Espacio entre columnas (0 para ninguno):", completar)

    def print_literal(self) -> None:
        def completar(texto: str) -> bool:
            espacio = _entero(texto)
            if espacio is None:
                return False
            self.franky.imprimir(ancho_columna=0, sp_between=espacio)
            return True

        self._pedir("Espacio entre columnas:", completar)

    def print_fixed(self) -> None:
        pasos = [
            {"name": "ancho", "prompt": "Ancho fijo de las columnas:", "validator": self._valida_entero},
            {"name": "espacio", "prompt": "Espacio entre columnas:", "validator": self._valida_entero},
        ]
        self._pasos(
            pasos,
            lambda datos: self.franky.imprimir(
                ancho_columna=int(datos["ancho"]), sp_between=int(datos["espacio"])
            ),
        )

    def print_personal(self) -> None:
        pasos = [
            {"name": "anchos", "prompt": "Lista de anchos, por ejemplo 3, 5, 8:", "validator": self._valida_lista},
            {"name": "resto", "prompt": "Ancho del resto (vacio para ajuste MAX):", "validator": self._valida_entero_opcional},
            {"name": "espacio", "prompt": "Espacio entre columnas:", "validator": self._valida_entero},
        ]

        def completar(datos: dict[str, str]) -> None:
            anchos = _lista(datos["anchos"])
            self.franky.imprimir(
                lista=[int(ancho) for ancho in anchos or []],
                ancho_columna=_entero(datos["resto"], permite_vacio=True),
                sp_between=int(datos["espacio"]),
            )

        self._pasos(pasos, completar)

    def print_from_to(self) -> None:
        pasos = [
            {"name": "desde", "prompt": "Fila inicial (vacio para 0):", "validator": self._valida_entero_opcional},
            {"name": "hasta", "prompt": "Fila final (vacio para el final):", "validator": self._valida_entero_opcional},
            {"name": "anchos", "prompt": "Lista de anchos (vacio para ninguna):", "validator": self._valida_lista_opcional},
            {"name": "ancho", "prompt": "Ancho fijo (vacio para MAX):", "validator": self._valida_entero_opcional},
            {"name": "espacio", "prompt": "Espacio entre columnas:", "validator": self._valida_entero},
        ]

        def completar(datos: dict[str, str]) -> None:
            lista = _lista(datos["anchos"], permite_vacio=True)
            self.franky.imprimir(
                fila_from=_entero(datos["desde"], permite_vacio=True) or 0,
                fila_to=_entero(datos["hasta"], permite_vacio=True),
                lista=[int(ancho) for ancho in lista] if lista else None,
                ancho_columna=_entero(datos["ancho"], permite_vacio=True),
                sp_between=int(datos["espacio"]),
            )

        self._pasos(pasos, completar)

    # ■ CONSULTAS GET
    def info_GETTING(self) -> None:
        print(
            "GET permite obtener celdas o valores por nombre, fila, columna "
            "y rangos de filas o columnas. Los indices empiezan en 0."
        )

    def get_celda(self) -> None:
        pasos = [
            {"name": "celda", "prompt": "Nombre de celda, por ejemplo B:2:"},
            {"name": "tipo", "prompt": "Escribe 1 para el valor o 2 para el objeto Celda:"},
        ]

        def completar(datos: dict[str, str]) -> None:
            if datos["tipo"] not in ("1", "2"):
                print("Tipo no valido. Usa 1 o 2.")
                return
            resultado = self.franky.getting(celda=datos["celda"], b_valor=datos["tipo"] == "1")
            print(resultado if resultado is not None else "Celda no encontrada.")

        self._pasos(pasos, completar)

    def get_fila_columna(self) -> None:
        pasos = [
            {"name": "fila", "prompt": "Fila:", "validator": self._valida_entero},
            {"name": "columna", "prompt": "Columna (numero o letra):"},
        ]

        def completar(datos: dict[str, str]) -> None:
            resultado = self.franky.getting(
                fila=int(datos["fila"]), columna=_valor(datos["columna"]), b_valor=False
            )
            print(resultado if resultado is not None else "Celda no encontrada.")

        self._pasos(pasos, completar)

    def get_fila(self) -> None:
        pasos = [
            {"name": "desde", "prompt": "Fila desde:", "validator": self._valida_entero},
            {"name": "hasta", "prompt": "Fila hasta:", "validator": self._valida_entero},
        ]
        self._pasos(
            pasos,
            lambda datos: print(self.franky.getting(
                fila=int(datos["desde"]), fila_to=int(datos["hasta"]), b_valor=True
            )),
        )

    def get_columna(self) -> None:
        pasos = [
            {"name": "desde", "prompt": "Columna desde (numero):", "validator": self._valida_entero},
            {"name": "hasta", "prompt": "Columna hasta (numero):", "validator": self._valida_entero},
        ]
        self._pasos(
            pasos,
            lambda datos: print(self.franky.getting(
                columna=int(datos["desde"]), columna_to=int(datos["hasta"]), b_valor=True
            )),
        )

    def get_matriz_values(self) -> None:
        print(self.franky.get_values())

    # ■ ESCRITURA PUSH
    def info_push(self) -> None:
        print(
            "PUSH introduce valores, listas o matrices desde una celda. "
            "Las listas pueden escribirse en horizontal (X) o vertical (Y)."
        )

    def matriz_to_tablero(self) -> None:
        pasos = [
            {"name": "celda", "prompt": "Celda inicial, por ejemplo A:0:"},
            {"name": "matriz", "prompt": "Matriz, por ejemplo [[1, 2], [3, 4]]:", "validator": self._valida_matriz},
        ]

        def completar(datos: dict[str, str]) -> None:
            self.franky.push(data_push=_matriz(datos["matriz"]), celda_inicio=datos["celda"])
            self.franky.imprimir(ancho_columna=0, sp_between=0)

        self._pasos(pasos, completar)

    def push_lista(self) -> None:
        pasos = [
            {"name": "lista", "prompt": "Lista, por ejemplo 1, 2, 3:", "validator": self._valida_lista},
            {"name": "celda", "prompt": "Celda inicial:"},
            {"name": "eje", "prompt": "Eje X (horizontal) o Y (vertical):"},
        ]

        def completar(datos: dict[str, str]) -> None:
            eje = datos["eje"].upper()
            if eje not in ("X", "Y"):
                print("Eje no valido. Usa X o Y.")
                return
            self.franky.push(
                data_push=_lista(datos["lista"]), celda_inicio=datos["celda"],
                b_lineal=True, eje=eje,
            )

        self._pasos(pasos, completar)

    def push_valor_over_fila(self) -> None:
        pasos = [
            {"name": "fila", "prompt": "Fila:", "validator": self._valida_entero},
            {"name": "valor", "prompt": "Valor:", "strip": False},
        ]

        def completar(datos: dict[str, str]) -> None:
            celda = self.franky.getting(celda=f"{self.franky.celda_inicio.letra}:{datos['fila']}")
            if not celda:
                print("Fila no encontrada.")
                return
            self.franky.push(
                data_push=_valor(datos["valor"]), celda_inicio=celda.nombre_celda,
                b_lineal=False, eje="X", repetir=True,
            )

        self._pasos(pasos, completar)

    def push_valor_over_columna(self) -> None:
        pasos = [
            {"name": "columna", "prompt": "Columna (numero):", "validator": self._valida_entero},
            {"name": "valor", "prompt": "Valor:", "strip": False},
        ]

        def completar(datos: dict[str, str]) -> None:
            celda = self.franky.getting(columna=int(datos["columna"]), fila=0)
            if not celda:
                print("Columna no encontrada.")
                return
            self.franky.push(
                data_push=_valor(datos["valor"]), celda_inicio=celda.nombre_celda,
                b_lineal=False, eje="Y", repetir=True,
            )

        self._pasos(pasos, completar)

    def push_celda(self) -> None:
        pasos = [
            {"name": "celda", "prompt": "Celda inicial:"},
            {"name": "valor", "prompt": "Valor:", "strip": False},
            {"name": "modo", "prompt": "L para separar el texto o C para conservar la cadena:"},
        ]

        def completar(datos: dict[str, str]) -> None:
            modo = datos["modo"].upper()
            if modo not in ("L", "C"):
                print("Modo no valido. Usa L o C.")
                return
            self.franky.push(
                data_push=_valor(datos["valor"]), celda_inicio=datos["celda"], b_lineal=modo == "L"
            )

        self._pasos(pasos, completar)

    def push_fila_columna(self) -> None:
        pasos = [
            {"name": "fila", "prompt": "Fila:", "validator": self._valida_entero},
            {"name": "columna", "prompt": "Columna:", "validator": self._valida_entero},
            {"name": "valor", "prompt": "Valor:", "strip": False},
        ]

        def completar(datos: dict[str, str]) -> None:
            celda = self.franky.getting(fila=int(datos["fila"]), columna=int(datos["columna"]))
            if not celda:
                print("Celda no encontrada.")
                return
            self.franky.push(
                data_push=_valor(datos["valor"]), celda_inicio=celda.nombre_celda, b_lineal=False
            )

        self._pasos(pasos, completar)

    # ■ BORRADO
    def info_DEL(self) -> None:
        print("DEL repone el valor inicial de una celda, una fila o una columna.")

    def del_celda(self) -> None:
        pasos = [
            {"name": "fila", "prompt": "Fila a borrar:", "validator": self._valida_entero},
            {"name": "columna", "prompt": "Columna a borrar (numero o letra):"},
        ]
        self._pasos(
            pasos,
            lambda datos: self.franky.delete(
                fila=int(datos["fila"]), columna=_valor(datos["columna"])
            ),
        )

    def del_fila(self) -> None:
        pasos = [
            {"name": "fila", "prompt": "Fila a borrar:", "validator": self._valida_entero},
            {"name": "confirmar", "prompt": "¿Continuar? (si/no):", "validator": self._valida_booleano},
        ]

        def completar(datos: dict[str, str]) -> None:
            if _booleano(datos["confirmar"]):
                self.franky.delete(fila=int(datos["fila"]))
                print("Fila borrada.")
            else:
                print("Borrado cancelado.")

        self._pasos(pasos, completar)

    def del_columna(self) -> None:
        pasos = [
            {"name": "columna", "prompt": "Columna a borrar (numero o letra):"},
            {"name": "confirmar", "prompt": "¿Continuar? (si/no):", "validator": self._valida_booleano},
        ]

        def completar(datos: dict[str, str]) -> None:
            if not _booleano(datos["confirmar"]):
                print("Borrado cancelado.")
                return
            celda = self.franky.get_celda(fila=0, columna=_valor(datos["columna"]))
            if not celda:
                print("Columna no encontrada.")
                return
            self.franky.delete(columna=celda.columna)
            print("Columna borrada.")

        self._pasos(pasos, completar)

    # ■ RANGOS
    def info_RANGO(self) -> None:
        print(
            "Un rango agrupa celdas con nombre, celda inicial y dimension. "
            "Puede consultarse, imprimirse, eliminarse y sincronizarse con PULL."
        )

    def crear_rango(self) -> None:
        pasos = [
            {"name": "nombre", "prompt": "Nombre del rango:"},
            {"name": "celda", "prompt": "Celda inicial, por ejemplo A:0:"},
            {"name": "dimension", "prompt": "Dimension 3x4 o celda final M:8:"},
        ]

        def completar(datos: dict[str, str]) -> None:
            rango = self.franky.crear_rango(
                nombre=datos["nombre"], celda_inicio=datos["celda"], dimension=datos["dimension"]
            )
            print("Rango creado." if rango else "No se pudo crear el rango.")

        self._pasos(pasos, completar)

    def buscar_rango(self) -> None:
        def completar(nombre: str) -> bool:
            resultado = self.franky if not nombre.strip() else self.franky.buscar_rango(nombre_rango=nombre)
            print(resultado if resultado else "Rango no encontrado.")
            return True

        self._pedir("Nombre del rango (vacio muestra el tablero):", completar)

    def delete_rango(self) -> None:
        def completar(nombre: str) -> bool:
            resultado = self.franky.delete(rango=nombre, b_rango=True)
            print(resultado if resultado else "Rango no encontrado.")
            return True

        self._pedir("Nombre del rango a eliminar:", completar)

    def print_rango(self) -> None:
        def completar(nombre: str) -> bool:
            rango = self.franky.buscar_rango(nombre_rango=nombre)
            if not rango:
                print("Rango no encontrado.")
                return False
            rango.imprimir(sp_between=2)
            return True

        self._pedir("Nombre del rango a imprimir:", completar)

    def ver_info_rangos(self) -> None:
        pasos = [
            {"name": "nombre", "prompt": "Nombre exacto (puede quedar vacio):"},
            {"name": "like", "prompt": "Filtro parcial LIKE (puede quedar vacio):"},
            {"name": "flag", "prompt": "Flag (puede quedar vacio):"},
        ]
        self._pasos(
            pasos,
            lambda datos: self.franky.ver_rangos(
                nombre_rango=datos["nombre"], like_name=datos["like"], flag=datos["flag"]
            ),
        )

    def pull(self) -> None:
        def completar(nombre: str) -> bool:
            if nombre.strip():
                self.franky.pull(rango=nombre)
            else:
                self.franky.pull_all()
            print("Datos enviados al rango o rangos seleccionados.")
            return True

        self._pedir("Nombre del rango (vacio para todos):", completar)

    # ■ MISCELANEA (sin opciones de color)
    def push_masivo(self) -> None:
        matriz = [[False, None, "Kun"], [4, 5.5, 6, "Ey You"], [True, 1, "Vygostsky"]]

        def completar(celda: str) -> bool:
            self.franky.push(data_push=matriz, celda_inicio=celda)
            print(f"Matriz insertada: {matriz}")
            self.franky.imprimir(ancho_columna=0, sp_between=0)
            return True

        self._pedir("Celda inicial para la matriz:", completar)

    # def impresion_masiva(self) -> None:
    #     matriz = [["wIP", 12, "14", 16], [23, "25", 27], [True, "WIP", None]]
    #     rango = Rango(
    #         nombre_rango="r2d2", celda_inicio="B:0", dimension="5x5", valor_default="-"
    #     )
    #     rango.push(data_push=matriz, celda_inicio="C:2")
    #     print("Rango de demostracion en modo MAX:")
    #     rango.imprimir(sp_between=2)

    def get_datos_generales(self) -> None:
        print(f"Ultima fila usada: {self.franky.last_fila_used()}")
        print(f"Ultima columna usada: {self.franky.get_last_columna_used()}")
        print(f"Maximos por columna: {self.franky.get_lst_max_columnas()}")
        print(f"Longitudes por fila: {self.franky.get_lstlen_valores_xfila()}")

    def cambia_cabecera(self) -> None:
        def completar(texto: str) -> bool:
            if not texto:
                print("Cabecera sin cambios.")
                return True
            self.franky.set_head(data_push=texto)
            print("Cabecera actualizada.")
            return True

        self._pedir("Nueva cabecera (vacio para cancelar):", completar)

    def cambia_pie(self) -> None:
        def completar(texto: str) -> bool:
            if not texto.strip():
                print("Pie sin cambios.")
                return True
            valores = _lista(texto)
            if valores is None:
                return False
            self.franky.set_pie(data_push=valores)
            print("Pie actualizado.")
            return True

        self._pedir("Nuevo pie como lista o valores separados por comas:", completar)

    def set_estilo_marco(self) -> None:
        def completar(estilo: str) -> bool:
            if not estilo.strip():
                print("Escribe un nombre de estilo.")
                return False
            self.franky.style(estilo=estilo.strip())
            print(f"Estilo cambiado a {estilo.strip()}.")
            self.franky.imprimir()
            return True

        self._pedir(
            "Estilo: franky, default, unicode, doble, vacio, moderno o elegante:", completar
        )
