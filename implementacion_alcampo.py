"""
Sistema alCampo - Implementación del Diagrama de Clases
Proyecto Final - Programación Orientada a Objetos

Características implementadas:
- Clases y Objetos
- Herencia Simple y Múltiple
- Clases Abstractas y Métodos Abstractos
- Interfaces (usando ABC)
- Composición y Agregación
- Polimorfismo
- Sobrecarga de operadores
- Excepciones personalizadas
- Principios SOLID
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Optional
import re


# ==================== EXCEPCIONES PERSONALIZADAS ====================

class AutenticacionException(Exception):
    """Excepción para errores de autenticación"""
    def __init__(self, mensaje: str, codigo: int = 401):
        self.mensaje = mensaje
        self.codigo = codigo
        super().__init__(self.mensaje)


class ValidacionException(Exception):
    """Excepción para errores de validación de datos"""
    def __init__(self, mensaje: str, campo: str):
        self.mensaje = mensaje
        self.campo = campo
        super().__init__(f"{campo}: {mensaje}")


class PermisoException(Exception):
    """Excepción para errores de permisos"""
    def __init__(self, mensaje: str, permiso_requerido: str):
        self.mensaje = mensaje
        self.permiso_requerido = permiso_requerido
        super().__init__(f"Permiso requerido: {permiso_requerido}. {mensaje}")


# ==================== INTERFACES (ABC) ====================

class ICrudable(ABC):
    """Interfaz para operaciones CRUD"""
    
    @abstractmethod
    def crear(self) -> bool:
        """Crear la entidad"""
        pass
    
    @abstractmethod
    def modificar(self, datos: Dict) -> bool:
        """Modificar la entidad"""
        pass
    
    @abstractmethod
    def eliminar(self) -> bool:
        """Eliminar la entidad (lógicamente)"""
        pass


class IReportable(ABC):
    """Interfaz para generación de reportes"""
    
    @abstractmethod
    def generar_reporte(self, tipo: str, filtros: Dict) -> 'Reporte':
        """Generar un reporte"""
        pass


# ==================== CLASES DE VALIDACIÓN ====================

class ValidadorDatos:
    """Clase utilitaria para validación de datos (Principio SRP)"""
    
    @staticmethod
    def validar_email(email: str) -> bool:
        """Valida formato de email"""
        patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(patron, email):
            raise ValidacionException("Formato de email inválido", "email")
        return True
    
    @staticmethod
    def validar_password(password: str) -> bool:
        """Valida que la contraseña tenga al menos 8 caracteres"""
        if len(password) < 8:
            raise ValidacionException(
                "La contraseña debe tener al menos 8 caracteres", 
                "password"
            )
        return True
    
    @staticmethod
    def validar_telefono(telefono: str) -> bool:
        """Valida formato de teléfono"""
        patron = r'^\d{10}$'
        if not re.match(patron, telefono):
            raise ValidacionException(
                "El teléfono debe tener 10 dígitos", 
                "telefono"
            )
        return True
    
    @staticmethod
    def validar_codigo_capitulo(codigo: str) -> bool:
        """Valida formato de código de capítulo"""
        if len(codigo) < 3:
            raise ValidacionException(
                "El código debe tener al menos 3 caracteres", 
                "codigo"
            )
        return True


# ==================== ENTIDAD: PERFIL ====================

class Perfil(ICrudable):
    """Clase que representa el perfil y permisos de un usuario"""
    
    def __init__(self, nombre: str, descripcion: str = ""):
        self.id: Optional[int] = None
        self.nombre = nombre
        self.descripcion = descripcion
        self.permisos: List[str] = []
    
    def crear(self) -> bool:
        """Crear el perfil en el sistema"""
        # Aquí iría la lógica de persistencia
        print(f"Perfil '{self.nombre}' creado")
        return True
    
    def modificar(self, datos: Dict) -> bool:
        """Modificar datos del perfil"""
        if 'nombre' in datos:
            self.nombre = datos['nombre']
        if 'descripcion' in datos:
            self.descripcion = datos['descripcion']
        return True
    
    def eliminar(self) -> bool:
        """Eliminar el perfil"""
        print(f"Perfil '{self.nombre}' eliminado")
        return True
    
    def agregar_permiso(self, permiso: str) -> None:
        """Agregar un permiso al perfil"""
        if permiso not in self.permisos:
            self.permisos.append(permiso)
    
    def remover_permiso(self, permiso: str) -> None:
        """Remover un permiso del perfil"""
        if permiso in self.permisos:
            self.permisos.remove(permiso)
    
    def tiene_permiso(self, permiso: str) -> bool:
        """Verificar si el perfil tiene un permiso específico"""
        return permiso in self.permisos
    
    def __str__(self) -> str:
        return f"Perfil: {self.nombre}"


# ==================== CLASE ABSTRACTA: USUARIO ====================

class Usuario(ABC):
    """
    Clase abstracta base para todos los tipos de usuarios
    Implementa el patrón Template Method para autenticación
    """
    
    def __init__(self, email: str, password: str, nombre: str, apellido: str):
        # Validar datos
        ValidadorDatos.validar_email(email)
        ValidadorDatos.validar_password(password)
        
        self._id: Optional[int] = None
        self._email = email
        self._password = self._hash_password(password)
        self._nombre = nombre
        self._apellido = apellido
        self._activo = False
        self._fecha_registro = datetime.now()
        self._perfil: Optional[Perfil] = None  # Composición
    
    @property
    def email(self) -> str:
        """Getter para email (encapsulamiento)"""
        return self._email
    
    @property
    def activo(self) -> bool:
        """Getter para estado activo"""
        return self._activo
    
    @staticmethod
    def _hash_password(password: str) -> str:
        """Simula el hash de la contraseña"""
        # En producción usar bcrypt o similar
        return f"hashed_{password}"
    
    @abstractmethod
    def autenticar(self, email: str, password: str) -> bool:
        """Método abstracto para autenticación (debe ser implementado)"""
        pass
    
    @abstractmethod
    def obtener_permisos(self) -> List[str]:
        """Método abstracto para obtener permisos del usuario"""
        pass
    
    def cambiar_password(self, password_actual: str, password_nuevo: str) -> bool:
        """Cambiar la contraseña del usuario"""
        if self._password != self._hash_password(password_actual):
            raise AutenticacionException("Contraseña actual incorrecta")
        
        ValidadorDatos.validar_password(password_nuevo)
        self._password = self._hash_password(password_nuevo)
        return True
    
    def modificar_perfil(self, datos: Dict) -> bool:
        """Modificar datos del perfil del usuario"""
        if 'nombre' in datos:
            self._nombre = datos['nombre']
        if 'apellido' in datos:
            self._apellido = datos['apellido']
        return True
    
    def activar(self) -> None:
        """Activar el usuario"""
        self._activo = True
    
    def desactivar(self) -> None:
        """Desactivar el usuario"""
        self._activo = False
    
    def verificar_permiso(self, permiso: str) -> bool:
        """Verificar si el usuario tiene un permiso específico"""
        if not self._perfil:
            return False
        return self._perfil.tiene_permiso(permiso)
    
    def __str__(self) -> str:
        return f"{self.__class__.__name__}: {self._nombre} {self._apellido} ({self._email})"
    
    def __eq__(self, other) -> bool:
        """Sobrecarga del operador == para comparar usuarios"""
        if not isinstance(other, Usuario):
            return False
        return self._email == other._email


# ==================== ENTIDADES: CATEGORIA, PRODUCTO, MUNICIPIO ====================

class Categoria(ICrudable):
    """Clase que representa una categoría de productos"""
    
    def __init__(self, nombre: str, descripcion: str = ""):
        self.id: Optional[int] = None
        self.nombre = nombre
        self.descripcion = descripcion
        self.fecha_creacion = datetime.now()
        self.activo = True
        self._productos: List['Producto'] = []  # Agregación
    
    def crear(self) -> bool:
        print(f"Categoría '{self.nombre}' creada")
        return True
    
    def modificar(self, datos: Dict) -> bool:
        if 'nombre' in datos:
            self.nombre = datos['nombre']
        if 'descripcion' in datos:
            self.descripcion = datos['descripcion']
        return True
    
    def eliminar(self) -> bool:
        self.activo = False
        return True
    
    def agregar_producto(self, producto: 'Producto') -> None:
        if producto not in self._productos:
            self._productos.append(producto)
    
    def listar_productos(self) -> List['Producto']:
        return self._productos.copy()
    
    def __str__(self) -> str:
        return f"Categoría: {self.nombre}"


class Producto(ICrudable):
    """Clase que representa un producto del sistema"""
    
    def __init__(self, nombre: str, descripcion: str, precio: float, unidad_medida: str):
        self.id: Optional[int] = None
        self.nombre = nombre
        self.descripcion = descripcion
        self.precio = precio
        self.unidad_medida = unidad_medida
        self.fecha_creacion = datetime.now()
        self.activo = True
        self.categoria: Optional[Categoria] = None  # Agregación
    
    def crear(self) -> bool:
        print(f"Producto '{self.nombre}' creado")
        return True
    
    def modificar(self, datos: Dict) -> bool:
        if 'nombre' in datos:
            self.nombre = datos['nombre']
        if 'precio' in datos:
            self.precio = datos['precio']
        if 'descripcion' in datos:
            self.descripcion = datos['descripcion']
        return True
    
    def eliminar(self) -> bool:
        self.activo = False
        return True
    
    def asignar_categoria(self, categoria: Categoria) -> None:
        """Asignar el producto a una categoría"""
        self.categoria = categoria
        categoria.agregar_producto(self)
    
    def obtener_capitulos(self) -> List['Capitulo']:
        """Obtener los capítulos donde está este producto"""
        # Implementación simplificada
        return []
    
    def __str__(self) -> str:
        return f"Producto: {self.nombre} - ${self.precio}/{self.unidad_medida}"


class Municipio(ICrudable):
    """Clase que representa un municipio"""
    
    def __init__(self, codigo: str, nombre: str, departamento: str):
        ValidadorDatos.validar_codigo_capitulo(codigo)
        self.id: Optional[int] = None
        self.codigo = codigo
        self.nombre = nombre
        self.departamento = departamento
        self.activo = True
    
    def crear(self) -> bool:
        print(f"Municipio '{self.nombre}' creado")
        return True
    
    def modificar(self, datos: Dict) -> bool:
        if 'nombre' in datos:
            self.nombre = datos['nombre']
        if 'departamento' in datos:
            self.departamento = datos['departamento']
        return True
    
    def eliminar(self) -> bool:
        self.activo = False
        return True
    
    def obtener_capitulos(self) -> List['Capitulo']:
        return []
    
    def __str__(self) -> str:
        return f"Municipio: {self.nombre}, {self.departamento}"


# ==================== ENTIDAD: CAPITULO ====================

class Capitulo(ICrudable, IReportable):
    """
    Clase que representa un capítulo del sistema
    Implementa múltiples interfaces (ICrudable, IReportable)
    """
    
    def __init__(self, codigo: str, nombre: str, ubicacion: str, tipo_producto: str):
        ValidadorDatos.validar_codigo_capitulo(codigo)
        self.id: Optional[int] = None
        self.codigo = codigo
        self.nombre = nombre
        self.descripcion = ""
        self.ubicacion = ubicacion
        self.tipo_producto = tipo_producto
        self.fecha_creacion = datetime.now()
        self.activo = True
        self.admin_capitulo: Optional['AdminCapitulo'] = None
        self._productos: List[Producto] = []  # Composición
        self._municipios: List[Municipio] = []  # Composición
    
    def crear(self) -> bool:
        print(f"Capítulo '{self.nombre}' creado con código {self.codigo}")
        return True
    
    def modificar(self, datos: Dict) -> bool:
        if 'nombre' in datos:
            self.nombre = datos['nombre']
        if 'descripcion' in datos:
            self.descripcion = datos['descripcion']
        if 'tipo_producto' in datos:
            self.tipo_producto = datos['tipo_producto']
        return True
    
    def eliminar(self) -> bool:
        self.activo = False
        return True
    
    def agregar_producto(self, producto: Producto) -> None:
        if producto not in self._productos:
            self._productos.append(producto)
    
    def remover_producto(self, producto: Producto) -> None:
        if producto in self._productos:
            self._productos.remove(producto)
    
    def agregar_municipio(self, municipio: Municipio) -> None:
        if municipio not in self._municipios:
            self._municipios.append(municipio)
    
    def remover_municipio(self, municipio: Municipio) -> None:
        if municipio in self._municipios:
            self._municipios.remove(municipio)
    
    def obtener_usuarios(self) -> List[Usuario]:
        return []
    
    def generar_reporte(self, tipo: str = "general", filtros: Dict = None) -> 'Reporte':
        """Generar reporte del capítulo"""
        from datetime import datetime
        reporte = Reporte(
            tipo=tipo,
            titulo=f"Reporte del Capítulo {self.nombre}",
            contenido=f"Información del capítulo {self.codigo}",
            generado_por=self.admin_capitulo
        )
        return reporte
    
    def __str__(self) -> str:
        return f"Capítulo: {self.nombre} ({self.codigo})"
    
    def __len__(self) -> int:
        """Sobrecarga del operador len() para obtener cantidad de productos"""
        return len(self._productos)


# ==================== USUARIOS CONCRETOS ====================

class AdminSistema(Usuario, IReportable):
    """
    Administrador del Sistema
    Hereda de Usuario e implementa IReportable
    """
    
    def __init__(self, email: str, password: str, nombre: str, apellido: str):
        super().__init__(email, password, nombre, apellido)
        self._nivel_acceso = "SUPER_ADMIN"
        # Crear perfil con todos los permisos
        self._perfil = Perfil("Administrador Sistema", "Acceso total al sistema")
        self._perfil.agregar_permiso("administrar_usuarios")
        self._perfil.agregar_permiso("administrar_capitulos")
        self._perfil.agregar_permiso("administrar_productos")
        self._perfil.agregar_permiso("administrar_categorias")
        self._perfil.agregar_permiso("generar_reportes_sistema")
    
    def autenticar(self, email: str, password: str) -> bool:
        """Implementación del método abstracto de autenticación"""
        if email != self._email:
            raise AutenticacionException("Email incorrecto")
        if self._hash_password(password) != self._password:
            raise AutenticacionException("Contraseña incorrecta")
        if not self._activo:
            raise AutenticacionException("Usuario inactivo")
        return True
    
    def obtener_permisos(self) -> List[str]:
        """Obtener lista de permisos"""
        return self._perfil.permisos if self._perfil else []
    
    def administrar_usuarios(self) -> None:
        """Administrar usuarios del sistema"""
        if not self.verificar_permiso("administrar_usuarios"):
            raise PermisoException(
                "No tiene permiso para administrar usuarios",
                "administrar_usuarios"
            )
        print("Administrando usuarios del sistema...")
    
    def administrar_capitulos(self) -> None:
        """Administrar capítulos del sistema"""
        if not self.verificar_permiso("administrar_capitulos"):
            raise PermisoException(
                "No tiene permiso para administrar capítulos",
                "administrar_capitulos"
            )
        print("Administrando capítulos del sistema...")
    
    def administrar_categorias(self) -> None:
        """Administrar categorías"""
        print("Administrando categorías...")
    
    def administrar_productos(self) -> None:
        """Administrar productos"""
        print("Administrando productos...")
    
    def generar_reporte(self, tipo: str = "sistema", filtros: Dict = None) -> 'Reporte':
        """Generar reporte del sistema"""
        if filtros is None:
            filtros = {}
        
        reporte = Reporte(
            tipo=tipo,
            titulo=f"Reporte del Sistema - {tipo}",
            contenido="Contenido del reporte del sistema",
            generado_por=self
        )
        return reporte


class AdminCapitulo(Usuario, IReportable):
    """
    Administrador de Capítulo
    Hereda de Usuario e implementa IReportable
    """
    
    def __init__(self, email: str, password: str, nombre: str, apellido: str):
        super().__init__(email, password, nombre, apellido)
        self.capitulo_asignado: Optional[Capitulo] = None
        # Crear perfil con permisos de capítulo
        self._perfil = Perfil("Administrador Capítulo", "Administra un capítulo específico")
        self._perfil.agregar_permiso("administrar_usuarios_capitulo")
        self._perfil.agregar_permiso("modificar_capitulo")
        self._perfil.agregar_permiso("asociar_productos_municipios")
        self._perfil.agregar_permiso("generar_reportes_capitulo")
    
    def autenticar(self, email: str, password: str) -> bool:
        """Implementación del método abstracto de autenticación"""
        if email != self._email:
            raise AutenticacionException("Email incorrecto")
        if self._hash_password(password) != self._password:
            raise AutenticacionException("Contraseña incorrecta")
        if not self._activo:
            raise AutenticacionException("Usuario inactivo")
        return True
    
    def obtener_permisos(self) -> List[str]:
        """Obtener lista de permisos"""
        return self._perfil.permisos if self._perfil else []
    
    def asignar_capitulo(self, capitulo: Capitulo) -> None:
        """Asignar capítulo al administrador"""
        self.capitulo_asignado = capitulo
        if capitulo:
            capitulo.admin_capitulo = self
    
    def administrar_usuarios_capitulo(self) -> None:
        """Administrar usuarios del capítulo"""
        if self.capitulo_asignado is None:
            raise Exception("No tiene un capítulo asignado")
        print(f"Administrando usuarios del capítulo {self.capitulo_asignado.nombre}")
    
    def modificar_info_capitulo(self, datos: Dict) -> bool:
        """Modificar información del capítulo asignado"""
        if self.capitulo_asignado is None:
            raise Exception("No tiene un capítulo asignado")
        return self.capitulo_asignado.modificar(datos)
    
    def asociar_productos_municipios(self, producto: Producto, municipio: Municipio) -> None:
        """Asociar productos y municipios al capítulo"""
        if self.capitulo_asignado is None:
            raise Exception("No tiene un capítulo asignado")
        self.capitulo_asignado.agregar_producto(producto)
        self.capitulo_asignado.agregar_municipio(municipio)
    
    def activar_usuario(self, usuario: 'UsuarioWeb') -> bool:
        """Activar un usuario web en el capítulo"""
        if not self.verificar_permiso("administrar_usuarios_capitulo"):
            raise PermisoException(
                "No tiene permiso para activar usuarios",
                "administrar_usuarios_capitulo"
            )
        usuario.activar()
        usuario.aprobar()
        return True
    
    def generar_reporte(self, tipo: str = "capitulo", filtros: Dict = None) -> 'Reporte':
        """Generar reporte del capítulo"""
        if self.capitulo_asignado is None:
            raise Exception("No tiene un capítulo asignado")
        
        if filtros is None:
            filtros = {}
        
        reporte = Reporte(
            tipo=tipo,
            titulo=f"Reporte del Capítulo {self.capitulo_asignado.nombre}",
            contenido=f"Contenido del reporte del capítulo {self.capitulo_asignado.codigo}",
            generado_por=self
        )
        return reporte


class UsuarioWeb(Usuario):
    """
    Usuario Web (Productor, Consultor, Transformador)
    Hereda de Usuario
    """
    
    def __init__(self, email: str, password: str, nombre: str, apellido: str, tipo_usuario: str):
        super().__init__(email, password, nombre, apellido)
        self._tipo_usuario = tipo_usuario  # productor, consultor, transformador
        self.capitulo_solicitado: Optional[Capitulo] = None
        self._aprobado = False
        # Crear perfil básico
        self._perfil = Perfil(f"Usuario {tipo_usuario}", "Usuario web del sistema")
        self._perfil.agregar_permiso("consultar_productos")
        self._perfil.agregar_permiso("ver_informacion")
    
    def autenticar(self, email: str, password: str) -> bool:
        """Implementación del método abstracto de autenticación"""
        if email != self._email:
            raise AutenticacionException("Email incorrecto")
        if self._hash_password(password) != self._password:
            raise AutenticacionException("Contraseña incorrecta")
        if not self._activo:
            raise AutenticacionException("Usuario inactivo")
        if not self._aprobado:
            raise AutenticacionException("Usuario pendiente de aprobación")
        return True
    
    def obtener_permisos(self) -> List[str]:
        """Obtener lista de permisos"""
        return self._perfil.permisos if self._perfil else []
    
    @classmethod
    def autoregistrarse(cls, datos: Dict) -> 'UsuarioWeb':
        """
        Método de clase para auto-registro de usuarios
        Implementa el patrón Factory Method
        """
        try:
            usuario = cls(
                email=datos['email'],
                password=datos['password'],
                nombre=datos['nombre'],
                apellido=datos['apellido'],
                tipo_usuario=datos['tipo_usuario']
            )
            print(f"Usuario {usuario.email} auto-registrado. Pendiente de aprobación.")
            return usuario
        except ValidacionException as e:
            print(f"Error en validación: {e}")
            raise
    
    def solicitar_activacion_capitulo(self, capitulo: Capitulo) -> None:
        """Solicitar activación en un capítulo"""
        self.capitulo_solicitado = capitulo
        print(f"Solicitud de activación enviada al capítulo {capitulo.nombre}")
    
    def aprobar(self) -> None:
        """Aprobar el usuario (llamado por AdminCapitulo)"""
        self._aprobado = True
    
    def recuperar_password(self, email: str) -> bool:
        """Solicitar recuperación de contraseña"""
        if email != self._email:
            raise ValidacionException("Email no coincide", "email")
        print(f"Email de recuperación enviado a {email}")
        return True
    
    def consultar_productos(self) -> List[Producto]:
        """Consultar productos disponibles"""
        if not self.verificar_permiso("consultar_productos"):
            raise PermisoException(
                "No tiene permiso para consultar productos",
                "consultar_productos"
            )
        return []


# ==================== CLASE: REPORTE ====================

class Reporte:
    """Clase que representa un reporte generado"""
    
    def __init__(self, tipo: str, titulo: str, contenido: str, generado_por: Usuario):
        self.id: Optional[int] = None
        self.tipo = tipo
        self.titulo = titulo
        self.contenido = contenido
        self.fecha_generacion = datetime.now()
        self.generado_por = generado_por
        self.formato = "PDF"
    
    def crear(self) -> bool:
        print(f"Reporte '{self.titulo}' creado")
        return True
    
    def exportar(self, formato: str = "PDF") -> str:
        """Exportar el reporte en un formato específico"""
        self.formato = formato
        return f"Reporte exportado en formato {formato}"
    
    def guardar(self) -> bool:
        """Guardar el reporte"""
        print(f"Reporte guardado: {self.titulo}")
        return True
    
    def __str__(self) -> str:
        return f"Reporte: {self.titulo} ({self.tipo}) - {self.fecha_generacion}"


# ==================== SERVICIOS (GESTORES) ====================

class SistemaAutenticacion:
    """
    Singleton para gestionar autenticación
    Implementa el patrón Singleton
    """
    
    _instancia: Optional['SistemaAutenticacion'] = None
    
    def __new__(cls):
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._inicializado = False
        return cls._instancia
    
    def __init__(self):
        if self._inicializado:
            return
        self._usuarios_conectados: Dict[str, Usuario] = {}
        self._intentos_fallidos: Dict[str, int] = {}
        self._inicializado = True
    
    @classmethod
    def obtener_instancia(cls) -> 'SistemaAutenticacion':
        """Obtener la instancia única del sistema de autenticación"""
        return cls()
    
    def autenticar_usuario(self, email: str, password: str) -> Usuario:
        """Autenticar un usuario en el sistema"""
        # En producción, buscaría en una base de datos
        # Esta es una implementación simplificada
        raise NotImplementedError("Debe implementarse con acceso a datos")
    
    def cerrar_sesion(self, usuario: Usuario) -> None:
        """Cerrar sesión de un usuario"""
        if usuario.email in self._usuarios_conectados:
            del self._usuarios_conectados[usuario.email]
            print(f"Sesión cerrada para {usuario.email}")
    
    def validar_token(self, token: str) -> bool:
        """Validar un token de sesión"""
        # Implementación simplificada
        return True
    
    def registrar_intento_fallido(self, email: str) -> None:
        """Registrar un intento fallido de autenticación"""
        if email not in self._intentos_fallidos:
            self._intentos_fallidos[email] = 0
        self._intentos_fallidos[email] += 1
        
        if self._intentos_fallidos[email] >= 3:
            print(f"ALERTA: Múltiples intentos fallidos para {email}")
    
    def recuperar_password(self, email: str) -> bool:
        """Iniciar proceso de recuperación de contraseña"""
        token = f"token_{email}_{datetime.now().timestamp()}"
        return self.enviar_email_recuperacion(email, token)
    
    def enviar_email_recuperacion(self, email: str, token: str) -> bool:
        """Enviar email de recuperación"""
        print(f"Email de recuperación enviado a {email} con token {token}")
        return True


class GestorUsuarios:
    """Gestor para operaciones CRUD de usuarios"""
    
    def __init__(self):
        self._usuarios: List[Usuario] = []
    
    def crear_usuario(self, datos: Dict, tipo: str) -> Usuario:
        """Crear un nuevo usuario según el tipo"""
        if tipo == "admin_sistema":
            usuario = AdminSistema(
                datos['email'], 
                datos['password'], 
                datos['nombre'], 
                datos['apellido']
            )
        elif tipo == "admin_capitulo":
            usuario = AdminCapitulo(
                datos['email'], 
                datos['password'], 
                datos['nombre'], 
                datos['apellido']
            )
        elif tipo in ["productor", "consultor", "transformador"]:
            usuario = UsuarioWeb(
                datos['email'], 
                datos['password'], 
                datos['nombre'], 
                datos['apellido'],
                tipo
            )
        else:
            raise ValueError(f"Tipo de usuario inválido: {tipo}")
        
        self._usuarios.append(usuario)
        return usuario
    
    def modificar_usuario(self, usuario: Usuario, datos: Dict) -> bool:
        """Modificar datos de un usuario"""
        return usuario.modificar_perfil(datos)
    
    def eliminar_usuario(self, usuario: Usuario) -> bool:
        """Eliminar (desactivar) un usuario"""
        usuario.desactivar()
        return True
    
    def listar_usuarios(self, filtros: Dict = None) -> List[Usuario]:
        """Listar usuarios con filtros opcionales"""
        if filtros is None:
            return self._usuarios.copy()
        # Implementar lógica de filtros
        return self._usuarios.copy()
    
    def buscar_por_email(self, email: str) -> Optional[Usuario]:
        """Buscar un usuario por email"""
        for usuario in self._usuarios:
            if usuario.email == email:
                return usuario
        return None
    
    def activar_usuario(self, usuario: Usuario) -> bool:
        """Activar un usuario"""
        usuario.activar()
        return True
    
    def desactivar_usuario(self, usuario: Usuario) -> bool:
        """Desactivar un usuario"""
        usuario.desactivar()
        return True
    
    def cambiar_relacion_capitulo(self, usuario: Usuario, capitulo: Capitulo) -> bool:
        """Cambiar la relación usuario-capítulo"""
        if isinstance(usuario, UsuarioWeb):
            usuario.capitulo_solicitado = capitulo
            return True
        return False


class GestorCapitulos:
    """Gestor para operaciones CRUD de capítulos"""
    
    def __init__(self):
        self._capitulos: List[Capitulo] = []
    
    def crear_capitulo(self, datos: Dict) -> Capitulo:
        """Crear un nuevo capítulo"""
        capitulo = Capitulo(
            codigo=datos['codigo'],
            nombre=datos['nombre'],
            ubicacion=datos['ubicacion'],
            tipo_producto=datos['tipo_producto']
        )
        self._capitulos.append(capitulo)
        return capitulo
    
    def modificar_capitulo(self, capitulo: Capitulo, datos: Dict) -> bool:
        """Modificar un capítulo"""
        return capitulo.modificar(datos)
    
    def eliminar_capitulo(self, capitulo: Capitulo) -> bool:
        """Eliminar (desactivar) un capítulo"""
        return capitulo.eliminar()
    
    def listar_capitulos(self, filtros: Dict = None) -> List[Capitulo]:
        """Listar capítulos"""
        if filtros is None:
            return self._capitulos.copy()
        return self._capitulos.copy()
    
    def buscar_por_codigo(self, codigo: str) -> Optional[Capitulo]:
        """Buscar un capítulo por código"""
        for capitulo in self._capitulos:
            if capitulo.codigo == codigo:
                return capitulo
        return None
    
    def asociar_producto_municipio(
        self, 
        capitulo: Capitulo, 
        producto: Producto, 
        municipio: Municipio
    ) -> bool:
        """Asociar producto y municipio a un capítulo"""
        capitulo.agregar_producto(producto)
        capitulo.agregar_municipio(municipio)
        return True


class GestorProductos:
    """Gestor para operaciones CRUD de productos"""
    
    def __init__(self):
        self._productos: List[Producto] = []
    
    def crear_producto(self, datos: Dict) -> Producto:
        """Crear un nuevo producto"""
        producto = Producto(
            nombre=datos['nombre'],
            descripcion=datos['descripcion'],
            precio=datos['precio'],
            unidad_medida=datos['unidad_medida']
        )
        self._productos.append(producto)
        return producto
    
    def modificar_producto(self, producto: Producto, datos: Dict) -> bool:
        """Modificar un producto"""
        return producto.modificar(datos)
    
    def eliminar_producto(self, producto: Producto) -> bool:
        """Eliminar un producto"""
        return producto.eliminar()
    
    def listar_productos(self, filtros: Dict = None) -> List[Producto]:
        """Listar productos"""
        if filtros is None:
            return self._productos.copy()
        return self._productos.copy()
    
    def buscar_por_categoria(self, categoria: Categoria) -> List[Producto]:
        """Buscar productos por categoría"""
        return [p for p in self._productos if p.categoria == categoria]


class GestorCategorias:
    """Gestor para operaciones CRUD de categorías"""
    
    def __init__(self):
        self._categorias: List[Categoria] = []
    
    def crear_categoria(self, datos: Dict) -> Categoria:
        """Crear una nueva categoría"""
        categoria = Categoria(
            nombre=datos['nombre'],
            descripcion=datos.get('descripcion', '')
        )
        self._categorias.append(categoria)
        return categoria
    
    def modificar_categoria(self, categoria: Categoria, datos: Dict) -> bool:
        """Modificar una categoría"""
        return categoria.modificar(datos)
    
    def eliminar_categoria(self, categoria: Categoria) -> bool:
        """Eliminar una categoría"""
        return categoria.eliminar()
    
    def listar_categorias(self) -> List[Categoria]:
        """Listar todas las categorías"""
        return self._categorias.copy()


class GeneradorReportes:
    """
    Generador de reportes del sistema
    Implementa el patrón Strategy para diferentes tipos de reportes
    """
    
    def generar_reporte_sistema(
        self, 
        admin: AdminSistema, 
        filtros: Dict = None
    ) -> Reporte:
        """Generar reporte del sistema completo"""
        if filtros is None:
            filtros = {}
        
        datos = self._extraer_datos("sistema", filtros)
        contenido = self._formatear_reporte(datos, "PDF")
        
        reporte = Reporte(
            tipo="sistema",
            titulo="Reporte General del Sistema",
            contenido=contenido,
            generado_por=admin
        )
        self._guardar_reporte(reporte)
        return reporte
    
    def generar_reporte_capitulo(
        self,
        admin: AdminCapitulo,
        capitulo: Capitulo,
        filtros: Dict = None
    ) -> Reporte:
        """Generar reporte de un capítulo específico"""
        if filtros is None:
            filtros = {}
        
        datos = self._extraer_datos("capitulo", filtros)
        contenido = self._formatear_reporte(datos, "PDF")
        
        reporte = Reporte(
            tipo="capitulo",
            titulo=f"Reporte del Capítulo {capitulo.nombre}",
            contenido=contenido,
            generado_por=admin
        )
        self._guardar_reporte(reporte)
        return reporte
    
    def _extraer_datos(self, tipo: str, filtros: Dict) -> Dict:
        """Extraer datos según el tipo de reporte"""
        # Implementación simplificada
        return {"tipo": tipo, "filtros": filtros}
    
    def _formatear_reporte(self, datos: Dict, formato: str) -> str:
        """Formatear el reporte según el formato solicitado"""
        return f"Reporte formateado en {formato}"
    
    def _guardar_reporte(self, reporte: Reporte) -> bool:
        """Guardar el reporte"""
        return reporte.guardar()


# ==================== FUNCIÓN DE DEMOSTRACIÓN ====================

def demo_sistema():
    """
    Función de demostración del sistema
    Muestra el uso de todas las características implementadas
    """
    print("="*60)
    print("DEMO: Sistema alCampo")
    print("="*60)
    
    try:
        # 1. Crear gestores
        print("\n1. Creando gestores del sistema...")
        gestor_usuarios = GestorUsuarios()
        gestor_capitulos = GestorCapitulos()
        gestor_productos = GestorProductos()
        gestor_categorias = GestorCategorias()
        sistema_auth = SistemaAutenticacion.obtener_instancia()
        
        # 2. Crear Admin Sistema
        print("\n2. Creando Administrador del Sistema...")
        admin_sistema = gestor_usuarios.crear_usuario(
            {
                'email': 'admin@alcampo.com',
                'password': 'Admin123456',
                'nombre': 'Carlos',
                'apellido': 'Administrador'
            },
            tipo='admin_sistema'
        )
        admin_sistema.activar()
        print(f"   ✓ {admin_sistema}")
        
        # 3. Crear Categoría
        print("\n3. Creando Categoría de Productos...")
        categoria_cafe = gestor_categorias.crear_categoria({
            'nombre': 'Café',
            'descripcion': 'Productos derivados del café'
        })
        print(f"   ✓ {categoria_cafe}")
        
        # 4. Crear Producto
        print("\n4. Creando Producto...")
        producto_cafe = gestor_productos.crear_producto({
            'nombre': 'Café Orgánico Premium',
            'descripcion': 'Café de altura cultivado orgánicamente',
            'precio': 15000,
            'unidad_medida': 'kg'
        })
        producto_cafe.asignar_categoria(categoria_cafe)
        print(f"   ✓ {producto_cafe}")
        
        # 5. Crear Capítulo
        print("\n5. Creando Capítulo...")
        capitulo = gestor_capitulos.crear_capitulo({
            'codigo': 'CAP001',
            'nombre': 'Capítulo Risaralda',
            'ubicacion': 'Pereira, Risaralda',
            'tipo_producto': 'Café'
        })
        print(f"   ✓ {capitulo}")
        
        # 6. Crear Admin Capítulo
        print("\n6. Creando Administrador de Capítulo...")
        admin_capitulo = gestor_usuarios.crear_usuario(
            {
                'email': 'admin.capitulo@alcampo.com',
                'password': 'AdminCap123',
                'nombre': 'María',
                'apellido': 'Coordinadora'
            },
            tipo='admin_capitulo'
        )
        admin_capitulo.activar()
        admin_capitulo.asignar_capitulo(capitulo)
        print(f"   ✓ {admin_capitulo}")
        print(f"   ✓ Asignado al capítulo: {capitulo.nombre}")
        
        # 7. Crear Municipio
        print("\n7. Creando Municipio...")
        municipio = Municipio('66001', 'Pereira', 'Risaralda')
        
        # 8. Asociar Producto y Municipio al Capítulo
        print("\n8. Asociando Producto y Municipio al Capítulo...")
        admin_capitulo.asociar_productos_municipios(producto_cafe, municipio)
        print(f"   ✓ Producto '{producto_cafe.nombre}' asociado")
        print(f"   ✓ Municipio '{municipio.nombre}' asociado")
        print(f"   ✓ Capítulo tiene {len(capitulo)} productos")
        
        # 9. Auto-registro de Usuario Web
        print("\n9. Auto-registro de Usuario Web...")
        usuario_web = UsuarioWeb.autoregistrarse({
            'email': 'productor@email.com',
            'password': 'Prod123456',
            'nombre': 'Juan',
            'apellido': 'Productor',
            'tipo_usuario': 'productor'
        })
        usuario_web.solicitar_activacion_capitulo(capitulo)
        print(f"   ✓ {usuario_web}")
        
        # 10. Activar Usuario Web
        print("\n10. Activando Usuario Web...")
        admin_capitulo.activar_usuario(usuario_web)
        print(f"   ✓ Usuario activado y aprobado")
        
        # 11. Autenticación
        print("\n11. Probando Autenticación...")
        try:
            admin_sistema.autenticar('admin@alcampo.com', 'Admin123456')
            print("   ✓ Admin Sistema autenticado")
        except AutenticacionException as e:
            print(f"   ✗ Error: {e}")
        
        try:
            usuario_web.autenticar('productor@email.com', 'Prod123456')
            print("   ✓ Usuario Web autenticado")
        except AutenticacionException as e:
            print(f"   ✗ Error: {e}")
        
        # 12. Verificar Permisos
        print("\n12. Verificando Permisos...")
        print(f"   Admin Sistema - Permisos: {admin_sistema.obtener_permisos()[:3]}...")
        print(f"   Admin Capítulo - Permisos: {admin_capitulo.obtener_permisos()[:3]}...")
        print(f"   Usuario Web - Permisos: {usuario_web.obtener_permisos()}")
        
        # 13. Generar Reportes
        print("\n13. Generando Reportes...")
        generador = GeneradorReportes()
        
        reporte_sistema = generador.generar_reporte_sistema(admin_sistema)
        print(f"   ✓ {reporte_sistema}")
        
        reporte_capitulo = generador.generar_reporte_capitulo(
            admin_capitulo, 
            capitulo
        )
        print(f"   ✓ {reporte_capitulo}")
        
        # 14. Modificar datos
        print("\n14. Modificando datos...")
        capitulo.modificar({
            'descripcion': 'Capítulo especializado en café de alta calidad'
        })
        print(f"   ✓ Capítulo modificado")
        
        producto_cafe.modificar({'precio': 16000})
        print(f"   ✓ Producto actualizado: {producto_cafe}")
        
        # 15. Cambiar contraseña
        print("\n15. Cambiando contraseña...")
        usuario_web.cambiar_password('Prod123456', 'NuevaPass123')
        print("   ✓ Contraseña cambiada exitosamente")
        
        # 16. Manejo de Excepciones
        print("\n16. Probando Manejo de Excepciones...")
        try:
            ValidadorDatos.validar_email('email_invalido')
        except ValidacionException as e:
            print(f"   ✓ Excepción capturada: {e}")
        
        try:
            usuario_inactivo = UsuarioWeb(
                'test@test.com',
                'Test1234',
                'Test',
                'User',
                'productor'
            )
            usuario_inactivo.autenticar('test@test.com', 'Test1234')
        except AutenticacionException as e:
            print(f"   ✓ Excepción capturada: {e}")
        
        # 17. Polimorfismo
        print("\n17. Demostrando Polimorfismo...")
        usuarios = [admin_sistema, admin_capitulo, usuario_web]
        print("   Listado de usuarios (polimorfismo):")
        for u in usuarios:
            print(f"   - {u}")
        
        # 18. Sobrecarga de operadores
        print("\n18. Demostrando Sobrecarga de Operadores...")
        usuario1 = UsuarioWeb('user1@test.com', 'Pass1234', 'User', '1', 'productor')
        usuario2 = UsuarioWeb('user2@test.com', 'Pass1234', 'User', '2', 'productor')
        usuario3 = UsuarioWeb('user1@test.com', 'Pass1234', 'User', '1', 'productor')
        
        print(f"   usuario1 == usuario2: {usuario1 == usuario2}")
        print(f"   usuario1 == usuario3: {usuario1 == usuario3}")
        print(f"   len(capitulo): {len(capitulo)} productos")
        
        print("\n" + "="*60)
        print("✓ DEMO COMPLETADA EXITOSAMENTE")
        print("="*60)
        
    except Exception as e:
        print(f"\n✗ Error en la demo: {e}")
        import traceback
        traceback.print_exc()


# ==================== PUNTO DE ENTRADA ====================

if __name__ == "__main__":
    demo_sistema()
