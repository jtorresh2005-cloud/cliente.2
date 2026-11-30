from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import date, datetime, time, timedelta
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.engine import make_url
from email.message import EmailMessage
import hashlib
import os
import secrets
import smtplib
import pymysql
from datetime import timezone
from urllib.parse import urlencode

app = Flask(__name__)
CORS(app)  # Habilita la comunicación con React (puerto 5173)

# Configuración de la conexión a MySQL (XAMPP)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'MEYER_DATABASE_URI', 'mysql+pymysql://root:@localhost/meyer_spa_db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Si no se configura una clave, se usa una efímera: nunca una clave de ejemplo fija.
app.config['SECRET_KEY'] = os.environ.get('MEYER_SECRET_KEY') or secrets.token_urlsafe(48)
if not os.environ.get('MEYER_SECRET_KEY'):
    app.logger.warning('MEYER_SECRET_KEY no está configurada; las sesiones vencerán al reiniciar Flask.')

db = SQLAlchemy(app)

# =============================================================================
# 1. MODELOS DE BASE DE DATOS
# =============================================================================

class Cliente(db.Model):
    __tablename__ = 'cliente'
    id_cliente = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombres = db.Column(db.String(100), nullable=False)
    apellidos = db.Column(db.String(100), nullable=False)
    cedula = db.Column(db.String(20), unique=True, nullable=False)
    telefono = db.Column(db.String(20))
    correo = db.Column(db.String(120), unique=True, nullable=False)
    fecha_nacimiento = db.Column(db.Date)
    foto_url = db.Column(db.String(255))
    password_hash = db.Column(db.String(255), nullable=False)
    alergias_notas_medicas = db.Column(db.Text)

    citas = db.relationship('Cita', backref='cliente', lazy=True)
    notificaciones = db.relationship('Notificacion', backref='cliente', lazy=True)

class Auxiliar(db.Model):
    __tablename__ = 'auxiliar'
    id_auxiliar = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombres = db.Column(db.String(100), nullable=False)
    apellidos = db.Column(db.String(100), nullable=False)
    correo = db.Column(db.String(120), unique=True, nullable=False)
    telefono = db.Column(db.String(20))
    password_hash = db.Column(db.String(255), nullable=False)
    cargo = db.Column(db.String(50), nullable=False)
    foto_url = db.Column(db.String(255))

    citas = db.relationship('Cita', backref='auxiliar', lazy=True)
    horarios = db.relationship('Horario', backref='auxiliar', lazy=True)

class Servicio(db.Model):
    __tablename__ = 'servicio'
    id_servicio = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text)
    duracion_min = db.Column(db.Integer, nullable=False)
    precio = db.Column(db.Numeric(10, 2), nullable=False)

    citas = db.relationship('Cita', backref='servicio', lazy=True)

class Cabina(db.Model):
    __tablename__ = 'cabina'
    id_cabina = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(50), nullable=False)
    activa = db.Column(db.Boolean, default=True)

    citas = db.relationship('Cita', backref='cabina', lazy=True)

class Producto(db.Model):
    __tablename__ = 'producto'
    id_producto = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(100), nullable=False)
    marca = db.Column(db.String(100))
    stock_actual = db.Column(db.Integer, default=0)

class Promocion(db.Model):
    __tablename__ = 'promocion'
    id_promocion = db.Column(db.Integer, primary_key=True, autoincrement=True)
    titulo = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.Text)
    descuento_porcentaje = db.Column(db.Numeric(5, 2))
    precio_paquete = db.Column(db.Numeric(10, 2))
    vigente_desde = db.Column(db.Date)
    vigente_hasta = db.Column(db.Date)
    activa = db.Column(db.Boolean, default=True)
    banner_url = db.Column(db.String(255))

class Horario(db.Model):
    __tablename__ = 'horario'
    id_horario = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_auxiliar = db.Column(db.Integer, db.ForeignKey('auxiliar.id_auxiliar'), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    dia_semana = db.Column(db.String(20))
    hora_entrada = db.Column(db.Time, nullable=False)
    hora_salida = db.Column(db.Time, nullable=False)
    turno = db.Column(db.String(50))
    es_descanso = db.Column(db.Boolean, default=False)

class Cita(db.Model):
    __tablename__ = 'cita'
    id_cita = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_cliente = db.Column(db.Integer, db.ForeignKey('cliente.id_cliente'), nullable=False)
    id_auxiliar = db.Column(db.Integer, db.ForeignKey('auxiliar.id_auxiliar'), nullable=False)
    id_servicio = db.Column(db.Integer, db.ForeignKey('servicio.id_servicio'), nullable=False)
    id_cabina = db.Column(db.Integer, db.ForeignKey('cabina.id_cabina'), nullable=True)

    fecha = db.Column(db.Date, nullable=False)
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fin = db.Column(db.Time, nullable=False)
    estado = db.Column(db.String(30), default='Programada')
    calificacion = db.Column(db.Integer, nullable=True)

    procedimientos = db.relationship('Procedimiento', backref='cita', lazy=True)

class Procedimiento(db.Model):
    __tablename__ = 'procedimiento'
    id_procedimiento = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_cita = db.Column(db.Integer, db.ForeignKey('cita.id_cita'), nullable=False)
    descripcion = db.Column(db.Text)
    observaciones = db.Column(db.Text)
    inicio_real = db.Column(db.DateTime)
    fin_real = db.Column(db.DateTime)
    estado = db.Column(db.String(30), default='En proceso')
    codigo_auditoria = db.Column(db.String(100))

    firmas = db.relationship('Firma', backref='procedimiento', lazy=True)

class Firma(db.Model):
    __tablename__ = 'firma'
    id_firma = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_procedimiento = db.Column(db.Integer, db.ForeignKey('procedimiento.id_procedimiento'), nullable=False)
    tipo_firmante = db.Column(db.String(30), nullable=False)
    trazo_svg = db.Column(db.Text, nullable=False)
    fecha_firma = db.Column(db.DateTime, default=datetime.utcnow)

class Notificacion(db.Model):
    __tablename__ = 'notificacion'
    id_notificacion = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id_cliente = db.Column(db.Integer, db.ForeignKey('cliente.id_cliente'), nullable=False)
    titulo = db.Column(db.String(100), nullable=False)
    mensaje = db.Column(db.Text, nullable=False)
    leida = db.Column(db.Boolean, default=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)


# =============================================================================
# 2. ENDPOINTS API REST
# =============================================================================

def _json_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return None
    return body


def _parse_value(value, value_type):
    if value_type is date:
        return date.fromisoformat(value)
    if value_type is time:
        return time.fromisoformat(value)
    if value_type is datetime:
        return datetime.fromisoformat(value)
    return value


def _cita_json(cita):
    cliente = cita.cliente
    servicio = cita.servicio
    return {
        "id": cita.id_cita,
        "fecha": cita.fecha.isoformat(),
        "time": cita.hora_inicio.strftime("%I:%M %p") if cita.hora_inicio else None,
        "horaInicio": cita.hora_inicio.isoformat() if cita.hora_inicio else None,
        "horaFin": cita.hora_fin.isoformat() if cita.hora_fin else None,
        "title": servicio.nombre if servicio else "Procedimiento general",
        "duration": f"{servicio.duracion_min} min" if servicio else None,
        "client": f"{cliente.nombres} {cliente.apellidos}" if cliente else "Cliente",
        "clienteId": cliente.id_cliente if cliente else None,
        "cliente": _cliente_json(cliente) if cliente else None,
        "cabina": cita.cabina.nombre if cita.cabina else None,
        "status": cita.estado,
        "visits": f"{len(cliente.citas)} visitas" if cliente else None,
        "procedimientos": [_procedimiento_json(item) for item in cita.procedimientos],
    }


def _cliente_json(cliente):
    return {
        "id": cliente.id_cliente,
        "nombre": f"{cliente.nombres} {cliente.apellidos}",
        "nombres": cliente.nombres,
        "apellidos": cliente.apellidos,
        "cedula": cliente.cedula,
        "telefono": cliente.telefono,
        "correo": cliente.correo,
        "fechaNacimiento": cliente.fecha_nacimiento.isoformat() if cliente.fecha_nacimiento else None,
        "alergiasNotasMedicas": cliente.alergias_notas_medicas,
    }


def _horario_json(horario):
    if horario.es_descanso:
        turno = horario.turno or "Día de descanso"
    else:
        entrada = horario.hora_entrada.strftime("%H:%M")
        salida = horario.hora_salida.strftime("%H:%M")
        turno = f"{horario.turno + ' ' if horario.turno else ''}{entrada} -> {salida}"
    return {
        "id": horario.id_horario,
        "fecha": horario.fecha.isoformat(),
        "day": horario.dia_semana[:3] if horario.dia_semana else "",
        "date": horario.fecha.strftime("%d"),
        "shift": turno,
        "active": not horario.es_descanso,
        "rest": horario.es_descanso,
        "horaEntrada": horario.hora_entrada.isoformat(),
        "horaSalida": horario.hora_salida.isoformat(),
        "turno": horario.turno,
        "idAuxiliar": horario.id_auxiliar,
    }


def _update_record(record, body, fields):
    if not body:
        raise ValueError("Indica al menos un campo para actualizar.")
    unknown_fields = body.keys() - fields.keys()
    if unknown_fields:
        raise ValueError(f"Campos no permitidos: {', '.join(sorted(unknown_fields))}.")
    for field, (column, value_type) in fields.items():
        if field not in body:
            continue
        value = body[field]
        if value_type is bool:
            if not isinstance(value, bool):
                raise ValueError(f"'{field}' debe ser booleano.")
        elif value_type is int and isinstance(value, bool):
            raise ValueError(f"'{field}' debe ser un entero.")
        elif value is not None and value_type in (date, time, datetime):
            value = _parse_value(value, value_type)
        elif value is not None and not isinstance(value, value_type):
            raise ValueError(f"'{field}' tiene un tipo inválido.")
        setattr(record, column, value)


def _save_changes():
    try:
        db.session.commit()
        return None
    except IntegrityError:
        db.session.rollback()
        app.logger.exception("La actualización entra en conflicto con los datos existentes.")
        return jsonify({"error": "La actualización entra en conflicto con los datos existentes."}), 409
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("No se pudieron guardar los cambios en la base de datos.")
        return jsonify({"error": "No se pudieron guardar los cambios."}), 500


@app.errorhandler(SQLAlchemyError)
def handle_database_error(error):
    db.session.rollback()
    app.logger.exception("Error consultando la base de datos: %s", error)
    return jsonify({"error": "No fue posible completar la operación en la base de datos."}), 500


@app.route('/api/auxiliar/dashboard-summary', methods=['GET'])
def dashboard_summary():
    hoy = date.today()
    citas_hoy = Cita.query.filter(Cita.fecha == hoy)
    procedimientos_hoy = Procedimiento.query.join(Cita).filter(Cita.fecha == hoy)
    actor = _current_user()
    if actor.rol.nombre == 'auxiliar':
        auxiliar = _auxiliar_del_usuario(actor)
        if not auxiliar:
            return _deny_scope()
        citas_hoy = citas_hoy.filter(Cita.id_auxiliar == auxiliar.id_auxiliar)
        procedimientos_hoy = procedimientos_hoy.filter(Cita.id_auxiliar == auxiliar.id_auxiliar)
    dias = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
    meses = (
        "enero", "febrero", "marzo", "abril", "mayo", "junio",
        "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
    )
    return jsonify({
        "citasAgendadas": citas_hoy.count(),
        "enProceso": procedimientos_hoy.filter(Procedimiento.estado.ilike("en proceso")).count(),
        "finalizados": procedimientos_hoy.filter(Procedimiento.estado.ilike("finalizado")).count(),
        "fechaActual": (
            f"{dias[hoy.weekday()]}, {hoy.day} de "
            f"{meses[hoy.month - 1]} de {hoy.year}"
        ),
        "sede": "Barranquilla • Sede Principal"
    })

@app.route('/api/auxiliar/citas', methods=['GET'])
def get_citas_auxiliar():
    query = Cita.query
    fecha = request.args.get("fecha")
    id_auxiliar_raw = request.args.get("id_auxiliar")
    id_cliente_raw = request.args.get("id_cliente")
    try:
        id_auxiliar = int(id_auxiliar_raw) if id_auxiliar_raw else None
        id_cliente = int(id_cliente_raw) if id_cliente_raw else None
        if (id_auxiliar is not None and id_auxiliar <= 0) or (id_cliente is not None and id_cliente <= 0):
            raise ValueError
    except ValueError:
        return jsonify({"error": "'id_auxiliar' y 'id_cliente' deben ser enteros positivos."}), 400
    if fecha:
        try:
            query = query.filter(Cita.fecha == date.fromisoformat(fecha))
        except ValueError:
            return jsonify({"error": "'fecha' debe tener formato YYYY-MM-DD."}), 400
    if id_auxiliar:
        query = query.filter_by(id_auxiliar=id_auxiliar)
    if id_cliente:
        query = query.filter_by(id_cliente=id_cliente)
    actor = _current_user()
    if actor.rol.nombre == 'auxiliar':
        auxiliar = _auxiliar_del_usuario(actor)
        if not auxiliar or (id_auxiliar and auxiliar.id_auxiliar != id_auxiliar):
            return _deny_scope()
        query = query.filter(Cita.id_auxiliar == auxiliar.id_auxiliar)
    elif actor.rol.nombre == 'cliente':
        cliente = _cliente_del_usuario(actor)
        if not cliente or (id_cliente and cliente.id_cliente != id_cliente):
            return _deny_scope()
        query = query.filter(Cita.id_cliente == cliente.id_cliente)
    citas = query.order_by(Cita.fecha, Cita.hora_inicio).all()
    return jsonify([_cita_json(cita) for cita in citas])


@app.route('/api/auxiliar/citas/<int:cita_id>', methods=['GET', 'PATCH', 'PUT'])
def cita_detalle(cita_id):
    cita = db.session.get(Cita, cita_id)
    if not cita:
        return jsonify({"error": "Cita no encontrada."}), 404
    actor = _current_user()
    if actor.rol.nombre == 'auxiliar':
        auxiliar = _auxiliar_del_usuario(actor)
        if not auxiliar or cita.id_auxiliar != auxiliar.id_auxiliar:
            return _deny_scope()
    elif actor.rol.nombre == 'cliente':
        cliente = _cliente_del_usuario(actor)
        if not cliente or cita.id_cliente != cliente.id_cliente:
            return _deny_scope()
    if request.method == "GET":
        return jsonify(_cita_json(cita))

    body = _json_body()
    if body is None:
        return jsonify({"error": "Se requiere un objeto JSON."}), 400
    fields = {
        "fecha": ("fecha", date),
        "hora_inicio": ("hora_inicio", time),
        "hora_fin": ("hora_fin", time),
        "estado": ("estado", str),
        "id_auxiliar": ("id_auxiliar", int),
        "id_servicio": ("id_servicio", int),
        "id_cabina": ("id_cabina", int),
    }
    try:
        _update_record(cita, body, fields)
        for field in ("fecha", "hora_inicio", "hora_fin", "estado", "id_auxiliar", "id_servicio"):
            if field in body and body[field] is None:
                raise ValueError(f"'{field}' no puede ser nulo.")
        if "estado" in body and not cita.estado.strip():
            raise ValueError("'estado' no puede estar vacío.")
        if "id_auxiliar" in body and not db.session.get(Auxiliar, cita.id_auxiliar):
            raise ValueError("El auxiliar indicado no existe.")
        if "id_servicio" in body and not db.session.get(Servicio, cita.id_servicio):
            raise ValueError("El servicio indicado no existe.")
        if "id_cabina" in body and cita.id_cabina is not None and not db.session.get(Cabina, cita.id_cabina):
            raise ValueError("La cabina indicada no existe.")
        if cita.hora_inicio and cita.hora_fin and cita.hora_fin <= cita.hora_inicio:
            raise ValueError("'hora_fin' debe ser posterior a 'hora_inicio'.")
    except (TypeError, ValueError) as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400
    result = _save_changes()
    if result:
        return result
    return jsonify(_cita_json(cita))


@app.route('/api/clientes', methods=['GET'])
def get_clientes():
    actor = _current_user()
    query = Cliente.query
    if actor.rol.nombre == 'cliente':
        cliente = _cliente_del_usuario(actor)
        if not cliente:
            return _deny_scope()
        query = query.filter(Cliente.id_cliente == cliente.id_cliente)
    clientes = query.order_by(Cliente.apellidos, Cliente.nombres).all()
    return jsonify([_cliente_json(cliente) for cliente in clientes])


@app.route('/api/clientes/<int:cliente_id>', methods=['GET', 'PATCH', 'PUT'])
def cliente_detalle(cliente_id):
    cliente = db.session.get(Cliente, cliente_id)
    if not cliente:
        return jsonify({"error": "Cliente no encontrado."}), 404
    actor = _current_user()
    if actor.rol.nombre == 'cliente':
        propio = _cliente_del_usuario(actor)
        if not propio or propio.id_cliente != cliente.id_cliente:
            return _deny_scope()
    if request.method == "GET":
        return jsonify(_cliente_json(cliente))
    body = _json_body()
    if body is None:
        return jsonify({"error": "Se requiere un objeto JSON."}), 400
    fields = {
        "nombres": ("nombres", str),
        "apellidos": ("apellidos", str),
        "cedula": ("cedula", str),
        "telefono": ("telefono", str),
        "correo": ("correo", str),
        "fecha_nacimiento": ("fecha_nacimiento", date),
        "alergias_notas_medicas": ("alergias_notas_medicas", str),
    }
    try:
        _update_record(cliente, body, fields)
        for field in ("nombres", "apellidos", "cedula", "correo"):
            if field in body and body[field] is None:
                raise ValueError(f"'{field}' no puede ser nulo.")
        if (
            not cliente.nombres.strip()
            or not cliente.apellidos.strip()
            or not cliente.cedula.strip()
            or not cliente.correo.strip()
        ):
            raise ValueError("Nombres, apellidos, cédula y correo son obligatorios.")
    except (TypeError, ValueError) as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400
    result = _save_changes()
    if result:
        return result
    return jsonify(_cliente_json(cliente))


@app.route('/api/procedimientos', methods=['GET'])
def get_procedimientos():
    actor = _current_user()
    query = Procedimiento.query
    if actor.rol.nombre == 'auxiliar':
        auxiliar = _auxiliar_del_usuario(actor)
        if not auxiliar:
            return _deny_scope()
        query = query.join(Cita).filter(Cita.id_auxiliar == auxiliar.id_auxiliar)
    elif actor.rol.nombre == 'cliente':
        cliente = _cliente_del_usuario(actor)
        if not cliente:
            return _deny_scope()
        query = query.join(Cita).filter(Cita.id_cliente == cliente.id_cliente)
    procedimientos = query.order_by(Procedimiento.id_procedimiento).all()
    return jsonify([_procedimiento_json(procedimiento) for procedimiento in procedimientos])


def _procedimiento_json(procedimiento):
    return {
        "id": procedimiento.id_procedimiento,
        "idCita": procedimiento.id_cita,
        "descripcion": procedimiento.descripcion,
        "observaciones": procedimiento.observaciones,
        "inicioReal": procedimiento.inicio_real.isoformat() if procedimiento.inicio_real else None,
        "finReal": procedimiento.fin_real.isoformat() if procedimiento.fin_real else None,
        "estado": procedimiento.estado,
    }


@app.route('/api/procedimientos/<int:procedimiento_id>', methods=['GET', 'PATCH', 'PUT'])
def procedimiento_detalle(procedimiento_id):
    procedimiento = db.session.get(Procedimiento, procedimiento_id)
    if not procedimiento:
        return jsonify({"error": "Procedimiento no encontrado."}), 404
    actor = _current_user()
    if actor.rol.nombre == 'auxiliar':
        auxiliar = _auxiliar_del_usuario(actor)
        if not auxiliar or procedimiento.cita.id_auxiliar != auxiliar.id_auxiliar:
            return _deny_scope()
    elif actor.rol.nombre == 'cliente':
        cliente = _cliente_del_usuario(actor)
        if not cliente or procedimiento.cita.id_cliente != cliente.id_cliente:
            return _deny_scope()
    if request.method == "GET":
        return jsonify(_procedimiento_json(procedimiento))
    body = _json_body()
    if body is None:
        return jsonify({"error": "Se requiere un objeto JSON."}), 400
    fields = {
        "descripcion": ("descripcion", str),
        "observaciones": ("observaciones", str),
        "inicio_real": ("inicio_real", datetime),
        "fin_real": ("fin_real", datetime),
        "estado": ("estado", str),
    }
    try:
        _update_record(procedimiento, body, fields)
        if "estado" in body and not procedimiento.estado:
            raise ValueError("'estado' no puede estar vacío.")
        if procedimiento.estado and procedimiento.estado.casefold() == "en proceso" and not procedimiento.inicio_real:
            procedimiento.inicio_real = datetime.now()
        if procedimiento.estado and procedimiento.estado.casefold() == "finalizado" and not procedimiento.fin_real:
            procedimiento.fin_real = datetime.now()
        if procedimiento.inicio_real and procedimiento.fin_real and procedimiento.fin_real < procedimiento.inicio_real:
            raise ValueError("'fin_real' no puede ser anterior a 'inicio_real'.")
    except (TypeError, ValueError) as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400
    result = _save_changes()
    if result:
        return result
    return jsonify(_procedimiento_json(procedimiento))


@app.route('/api/horarios', methods=['GET'])
def get_horarios():
    query = Horario.query
    id_auxiliar_raw = request.args.get("id_auxiliar")
    try:
        id_auxiliar = int(id_auxiliar_raw) if id_auxiliar_raw else None
        if id_auxiliar is not None and id_auxiliar <= 0:
            raise ValueError
    except ValueError:
        return jsonify({"error": "'id_auxiliar' debe ser un entero positivo."}), 400
    if id_auxiliar:
        query = query.filter_by(id_auxiliar=id_auxiliar)
    actor = _current_user()
    if actor.rol.nombre == 'auxiliar':
        auxiliar = _auxiliar_del_usuario(actor)
        if not auxiliar or (id_auxiliar and id_auxiliar != auxiliar.id_auxiliar):
            return _deny_scope()
        query = query.filter(Horario.id_auxiliar == auxiliar.id_auxiliar)
    return jsonify([_horario_json(horario) for horario in query.order_by(Horario.fecha).all()])


@app.route('/api/horarios/<int:horario_id>', methods=['GET', 'PATCH', 'PUT'])
def horario_detalle(horario_id):
    horario = db.session.get(Horario, horario_id)
    if not horario:
        return jsonify({"error": "Horario no encontrado."}), 404
    actor = _current_user()
    if actor.rol.nombre == 'auxiliar':
        auxiliar = _auxiliar_del_usuario(actor)
        if not auxiliar or horario.id_auxiliar != auxiliar.id_auxiliar:
            return _deny_scope()
    if request.method == "GET":
        return jsonify(_horario_json(horario))
    body = _json_body()
    if body is None:
        return jsonify({"error": "Se requiere un objeto JSON."}), 400
    fields = {
        "fecha": ("fecha", date),
        "dia_semana": ("dia_semana", str),
        "hora_entrada": ("hora_entrada", time),
        "hora_salida": ("hora_salida", time),
        "turno": ("turno", str),
        "es_descanso": ("es_descanso", bool),
        "id_auxiliar": ("id_auxiliar", int),
    }
    try:
        _update_record(horario, body, fields)
        for field in ("fecha", "hora_entrada", "hora_salida", "id_auxiliar"):
            if field in body and body[field] is None:
                raise ValueError(f"'{field}' no puede ser nulo.")
        if "id_auxiliar" in body and not db.session.get(Auxiliar, horario.id_auxiliar):
            raise ValueError("El auxiliar indicado no existe.")
        if not horario.es_descanso and horario.hora_salida <= horario.hora_entrada:
            raise ValueError("'hora_salida' debe ser posterior a 'hora_entrada'.")
    except (TypeError, ValueError) as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400
    result = _save_changes()
    if result:
        return result
    return jsonify(_horario_json(horario))

@app.route('/api/auxiliar/horario', methods=['GET'])
def get_horario_auxiliar():
    hoy = date.today()
    inicio_semana = hoy - timedelta(days=hoy.weekday())
    fin_semana = inicio_semana + timedelta(days=6)
    query = Horario.query.filter(Horario.fecha.between(inicio_semana, fin_semana))
    id_auxiliar_raw = request.args.get("id_auxiliar")
    try:
        id_auxiliar = int(id_auxiliar_raw) if id_auxiliar_raw else None
        if id_auxiliar is not None and id_auxiliar <= 0:
            raise ValueError
    except ValueError:
        return jsonify({"error": "'id_auxiliar' debe ser un entero positivo."}), 400
    if id_auxiliar:
        query = query.filter_by(id_auxiliar=id_auxiliar)
    actor = _current_user()
    if actor.rol.nombre == 'auxiliar':
        auxiliar = _auxiliar_del_usuario(actor)
        if not auxiliar or (id_auxiliar and id_auxiliar != auxiliar.id_auxiliar):
            return _deny_scope()
        query = query.filter(Horario.id_auxiliar == auxiliar.id_auxiliar)
    horarios = query.order_by(Horario.fecha).all()
    dias_laborales = [horario for horario in horarios if not horario.es_descanso]
    horas_totales = sum(
        (datetime.combine(horario.fecha, horario.hora_salida) -
         datetime.combine(horario.fecha, horario.hora_entrada)).total_seconds() / 3600
        for horario in dias_laborales
    )
    descanso = next((horario.dia_semana for horario in horarios if horario.es_descanso), None)
    return jsonify({
        "resumen": {
            "diasLaborales": str(len(dias_laborales)),
            "horasTotales": f"{horas_totales:g}",
            "diaDescanso": descanso[:3] if descanso else "—",
        },
        "dias": [_horario_json(horario) for horario in horarios],
    })


# =============================================================================
# PORTAL DEL CLIENTE: pestañas "Mi horario" y "Promociones"
# Cada cliente solo ve y modifica sus propias citas.
# =============================================================================
ESTADOS_CANCELABLES = ('programada', 'confirmada', 'pendiente')


def _cliente_actual():
    actor = _current_user()
    return _cliente_del_usuario(actor) if actor else None


def _cita_cancelable(cita):
    futura = datetime.combine(cita.fecha, cita.hora_inicio) > datetime.now()
    return futura and (cita.estado or '').strip().lower() in ESTADOS_CANCELABLES


def _cita_cliente_json(cita):
    servicio, auxiliar = cita.servicio, cita.auxiliar
    return {
        "id": cita.id_cita,
        "reserva": f"MS-{cita.fecha.year}-{cita.id_cita:04d}",
        "fecha": cita.fecha.isoformat(),
        "horaInicio": cita.hora_inicio.isoformat(),
        "horaFin": cita.hora_fin.isoformat(),
        "servicio": servicio.nombre if servicio else "Procedimiento general",
        "descripcion": servicio.descripcion if servicio else None,
        "duracionMin": servicio.duracion_min if servicio else None,
        "auxiliar": f"{auxiliar.nombres} {auxiliar.apellidos}" if auxiliar else None,
        "cabina": cita.cabina.nombre if cita.cabina else None,
        "sede": "Meyer Spa · Sede principal",
        "estado": cita.estado,
        "puedeCancelar": _cita_cancelable(cita),
    }


@app.route('/api/cliente/citas', methods=['GET'])
def cliente_citas():
    cliente = _cliente_actual()
    if not cliente:
        return _deny_scope()
    citas = (Cita.query.filter_by(id_cliente=cliente.id_cliente)
             .order_by(Cita.fecha.desc(), Cita.hora_inicio.desc()).all())
    return jsonify([_cita_cliente_json(cita) for cita in citas])


@app.route('/api/cliente/citas/<int:cita_id>/cancelar', methods=['PATCH'])
def cliente_cancelar_cita(cita_id):
    cliente = _cliente_actual()
    cita = db.session.get(Cita, cita_id)
    # Una cita ajena responde igual que una inexistente para no revelar su existencia.
    if not cliente or not cita or cita.id_cliente != cliente.id_cliente:
        return jsonify({"error": "Cita no encontrada."}), 404
    if not _cita_cancelable(cita):
        return jsonify({"error": "Esta cita ya no se puede cancelar."}), 409
    cita.estado = 'Cancelada'
    resultado = _save_changes()
    if resultado:
        return resultado
    return jsonify(_cita_cliente_json(cita))


@app.route('/api/cliente/promociones', methods=['GET'])
def cliente_promociones():
    if not _cliente_actual():
        return _deny_scope()
    hoy = date.today()
    promociones = (Promocion.query
                   .filter(Promocion.activa.is_(True))
                   .filter(db.or_(Promocion.vigente_desde.is_(None), Promocion.vigente_desde <= hoy))
                   .filter(db.or_(Promocion.vigente_hasta.is_(None), Promocion.vigente_hasta >= hoy))
                   .order_by(Promocion.id_promocion).all())

    def numero(valor):
        return float(valor) if valor is not None else None

    # El precio normal sale de la tabla servicio: la descripción de la promoción es el nombre del servicio.
    servicios = {(sv.nombre or '').strip().lower(): sv for sv in Servicio.query.all()}

    def precios(p):
        """Devuelve (precio final, precio normal tachado) de la promoción."""
        sv = servicios.get((p.descripcion or '').strip().lower())
        normal = numero(sv.precio) if sv else None
        descuento, paquete = numero(p.descuento_porcentaje), numero(p.precio_paquete)
        if paquete is not None:
            final = paquete
        elif descuento and normal:
            final = round(normal * (1 - descuento / 100))
        else:
            final = None
        tachado = normal if (final is not None and normal and normal > final) else None
        return final, tachado

    resultado = []
    for p in promociones:
        final, tachado = precios(p)
        resultado.append({
            "id": p.id_promocion,
            "titulo": p.titulo,
            "descripcion": p.descripcion,
            "descuentoPorcentaje": numero(p.descuento_porcentaje),
            "precioFinal": final,
            "precioOriginal": tachado,
            "vigenteHasta": p.vigente_hasta.isoformat() if p.vigente_hasta else None,
            "bannerUrl": p.banner_url,
        })
    return jsonify(resultado)


def _norm(valor):
    return (valor or '').strip().lower()


def _terminada(cita, proc):
    """Una atención está terminada si la cita o su procedimiento figuran como finalizados/completados."""
    return (_norm(cita.estado).startswith(('finaliz', 'complet'))
            or bool(proc and _norm(proc.estado).startswith(('finaliz', 'complet'))))


def _en_proceso(cita, proc):
    """La atención ya empezó: la cita está 'en proceso/en curso' o el procedimiento tiene hora real de inicio."""
    return (_norm(cita.estado).startswith(('en proceso', 'en curso', 'en atenci'))
            or bool(proc and proc.inicio_real))


def _pasos_proceso(cita, proc):
    """Los 5 pasos del seguimiento. Avanzan solos según el estado de la cita, el procedimiento y la firma."""
    firmada = bool(proc and any('cliente' in _norm(f.tipo_firmante) for f in proc.firmas))
    terminada = _terminada(cita, proc)
    iniciada = _en_proceso(cita, proc)
    if terminada:
        completados = 5
    elif iniciada or firmada:
        completados = 3   # reserva, registro y autorización listos; sigue el procedimiento
    else:
        completados = 2   # reserva y registro del cliente ya existen; falta la firma
    detalle_firma = ('Firma registrada' if firmada else
                     'Autorización registrada' if (iniciada or terminada) else 'Pendiente de firma')
    titulos = [
        ('Reserva realizada', 'Tu cita fue agendada con éxito'),
        ('Cliente registrado', 'Tus datos están listos'),
        ('Autorización firmada', detalle_firma),
        ('Procedimiento en proceso', 'Estamos cuidando de ti'),
        ('Finalizado', 'Tu experiencia está completa'),
    ]
    return [{
        "titulo": titulo, "detalle": detalle,
        "estado": 'hecho' if i <= completados else ('actual' if i == completados + 1 else 'pendiente'),
    } for i, (titulo, detalle) in enumerate(titulos, start=1)]


@app.route('/api/cliente/procedimientos', methods=['GET'])
def cliente_procedimientos():
    cliente = _cliente_actual()
    if not cliente:
        return _deny_scope()
    citas = (Cita.query.filter_by(id_cliente=cliente.id_cliente)
             .order_by(Cita.fecha.asc(), Cita.hora_inicio.asc()).all())
    ids = [c.id_cita for c in citas]
    procs = {p.id_cita: p for p in Procedimiento.query.filter(Procedimiento.id_cita.in_(ids)).all()} if ids else {}

    vigentes = [c for c in citas
                if _norm(c.estado) != 'cancelada' and not _terminada(c, procs.get(c.id_cita))]
    en_curso = [c for c in vigentes if _en_proceso(c, procs.get(c.id_cita))]
    ahora = datetime.now()
    futuras = [c for c in vigentes if datetime.combine(c.fecha, c.hora_inicio) >= ahora]
    terminadas = [c for c in citas if _terminada(c, procs.get(c.id_cita))]
    # Actual: el que ya empezó; si no, la próxima cita; si no hay ninguna futura, la activa más reciente;
    # y si todo terminó, el último finalizado (se ve completo hasta que haya una cita nueva).
    actual = (en_curso[0] if en_curso else futuras[0] if futuras else vigentes[-1] if vigentes
              else terminadas[-1] if terminadas else None)

    anteriores = [c for c in reversed(citas)
                  if c is not actual and _terminada(c, procs.get(c.id_cita))]
    return jsonify({
        "actual": ({**_cita_cliente_json(actual),
                    "estado": "Finalizado" if _terminada(actual, procs.get(actual.id_cita)) else "En seguimiento",
                    "pasos": _pasos_proceso(actual, procs.get(actual.id_cita))} if actual else None),
        "anteriores": [{
            "id": c.id_cita,
            "servicio": c.servicio.nombre if c.servicio else "Procedimiento general",
            "fecha": c.fecha.isoformat(),
            "horaInicio": c.hora_inicio.isoformat(),
            "auxiliar": f"{c.auxiliar.nombres} {c.auxiliar.apellidos}" if c.auxiliar else None,
            "estado": "Finalizado",
        } for c in anteriores],
    })


# =============================================================================
# CAMPOS PERSONALIZADOS CONFIGURABLES POR MÓDULO
# =============================================================================
class CampoPersonalizado(db.Model):
    __tablename__ = 'campo_personalizado'
    id = db.Column(db.Integer, primary_key=True)
    modulo = db.Column(db.String(30), nullable=False, index=True)  # usuarios, citas, procedimientos
    nombre = db.Column(db.String(80), nullable=False)
    etiqueta = db.Column(db.String(120), nullable=False)
    tipo = db.Column(db.String(20), nullable=False, default='texto')
    opciones = db.Column(db.Text, nullable=False, default='[]')
    obligatorio = db.Column(db.Boolean, nullable=False, default=False)
    activo = db.Column(db.Boolean, nullable=False, default=True)
    creado_en = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

# =============================================================================
# 3. AUTENTICACIÓN Y CONTROL DE ACCESO BASADO EN ROLES (RBAC)
# =============================================================================
from functools import wraps
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from werkzeug.security import generate_password_hash, check_password_hash

rol_permiso = db.Table(
    'rbac_rol_permiso',
    db.Column('rol_id', db.Integer, db.ForeignKey('rbac_rol.id'), primary_key=True),
    db.Column('permiso_id', db.Integer, db.ForeignKey('rbac_permiso.id'), primary_key=True),
)

class Rol(db.Model):
    __tablename__ = 'rbac_rol'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(60), unique=True, nullable=False)
    descripcion = db.Column(db.String(255), default='')
    sistema = db.Column(db.Boolean, default=False, nullable=False)
    permisos = db.relationship('Permiso', secondary=rol_permiso, lazy='selectin')

class Permiso(db.Model):
    __tablename__ = 'rbac_permiso'
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(100), unique=True, nullable=False)
    modulo = db.Column(db.String(80), nullable=False)
    descripcion = db.Column(db.String(180), nullable=False)

class UsuarioSistema(db.Model):
    __tablename__ = 'rbac_usuario'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    correo = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    activo = db.Column(db.Boolean, default=True, nullable=False)
    rol_id = db.Column(db.Integer, db.ForeignKey('rbac_rol.id'), nullable=False)
    rol = db.relationship('Rol', lazy='joined')

# El orden define la jerarquía; los roles personalizados no heredan jerarquía.
ROLE_RANK = {'cliente': 1, 'auxiliar': 2, 'administrador': 3, 'super_admin': 4}
RETIRED_ROLES = {'especialista'}
PERMISOS_RBAC = [
    ('dashboard.ver', 'Panel principal', 'Ver indicadores y resumen'),
    ('agenda.ver', 'Agenda', 'Consultar las citas'),
    ('agenda.gestionar', 'Agenda', 'Crear, editar y cancelar citas'),
    ('clientes.ver', 'Clientes', 'Consultar fichas de clientes'),
    ('clientes.gestionar', 'Clientes', 'Crear y modificar clientes'),
    ('procedimientos.ver', 'Procedimientos', 'Consultar procedimientos'),
    ('procedimientos.gestionar', 'Procedimientos', 'Registrar y actualizar procedimientos'),
    ('horarios.ver', 'Horarios', 'Visualizar horarios y turnos'),
    ('horarios.gestionar', 'Horarios', 'Administrar horarios y turnos'),
    ('promociones.gestionar', 'Promociones', 'Crear y editar promociones'),
    ('reportes.ver', 'Reportes', 'Consultar reportes del negocio'),
    ('roles.gestionar', 'Usuarios y roles', 'Crear roles y asignar permisos'),
    ('configuracion.gestionar', 'Configuración', 'Modificar la configuración general'),
]
ROLE_DEFAULTS = {
    'administrador': [p[0] for p in PERMISOS_RBAC],
    'auxiliar': ['dashboard.ver', 'agenda.ver', 'agenda.gestionar', 'clientes.ver',
                 'procedimientos.ver', 'procedimientos.gestionar'],
    'cliente': ['agenda.ver'],
    'super_admin': [p[0] for p in PERMISOS_RBAC],
}

class TokenContrasena(db.Model):
    __tablename__ = 'rbac_token_contrasena'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('rbac_usuario.id'), nullable=False, index=True)
    token_hash = db.Column(db.String(64), nullable=False, unique=True, index=True)
    creado_en = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    vence_en = db.Column(db.DateTime, nullable=False)
    usado_en = db.Column(db.DateTime, nullable=True)
    habilita_activacion = db.Column(db.Boolean, nullable=False, default=False)


def _es_maestro(usuario):
    return usuario is not None and usuario.rol.nombre == 'super_admin'


def _es_administrador(usuario):
    return usuario is not None and usuario.rol.nombre in ('super_admin', 'administrador')


def _rol_visible_para(usuario, nombre_rol):
    return nombre_rol not in RETIRED_ROLES and (_es_maestro(usuario) or nombre_rol != 'super_admin')


def _puede_asignar_rol(usuario, rol):
    if not _es_administrador(usuario) or rol.nombre in RETIRED_ROLES:
        return False
    if _es_maestro(usuario):
        return True
    return ROLE_RANK.get(rol.nombre, 0) < ROLE_RANK['administrador']


def _auxiliar_del_usuario(usuario):
    return Auxiliar.query.filter(db.func.lower(Auxiliar.correo) == usuario.correo.lower()).first()


def _cliente_del_usuario(usuario):
    return Cliente.query.filter(db.func.lower(Cliente.correo) == usuario.correo.lower()).first()


def _deny_scope():
    return jsonify({'error': 'No tienes acceso a este recurso.'}), 403


def _correo_disponible():
    return bool(os.environ.get('MEYER_SMTP_HOST') and os.environ.get('MEYER_SMTP_FROM'))


def _enviar_correo_configuracion(usuario, token):
    if not _correo_disponible():
        raise RuntimeError('Configura MEYER_SMTP_HOST y MEYER_SMTP_FROM antes de invitar usuarios.')
    enlace_base = os.environ.get('MEYER_FRONTEND_URL', 'http://localhost:5173').rstrip('/')
    enlace = f"{enlace_base}/establecer-contrasena?{urlencode({'token': token})}"
    mensaje = EmailMessage()
    mensaje['Subject'] = 'Meyer Spa - Establece tu contraseña'
    mensaje['From'] = os.environ['MEYER_SMTP_FROM']
    mensaje['To'] = usuario.correo
    mensaje.set_content(
        f'Hola, {usuario.nombre}.\n\n'
        f'Tu usuario de Meyer Spa es: {usuario.correo}\n'
        f'Establece o cambia tu contraseña usando este enlace de un solo uso: {enlace}\n\n'
        'El enlace vence en 30 minutos. Si no solicitaste esto, ignora este correo.\n'
    )
    host = os.environ['MEYER_SMTP_HOST']
    port = int(os.environ.get('MEYER_SMTP_PORT', '587'))
    ssl = os.environ.get('MEYER_SMTP_SSL', '0') == '1'
    conexion = smtplib.SMTP_SSL(host, port, timeout=15) if ssl else smtplib.SMTP(host, port, timeout=15)
    with conexion as smtp:
        if not ssl and os.environ.get('MEYER_SMTP_TLS', '1') == '1':
            smtp.starttls()
        if os.environ.get('MEYER_SMTP_USER'):
            smtp.login(os.environ['MEYER_SMTP_USER'], os.environ.get('MEYER_SMTP_PASSWORD', ''))
        smtp.send_message(mensaje)


def _crear_token_configuracion(usuario, habilita_activacion=False):
    token = secrets.token_urlsafe(40)
    registro = TokenContrasena(
        usuario_id=usuario.id,
        token_hash=hashlib.sha256(token.encode('utf-8')).hexdigest(),
        vence_en=datetime.utcnow() + timedelta(minutes=30),
        habilita_activacion=habilita_activacion,
    )
    db.session.add(registro)
    return token

def _serializer():
    secret = app.config['SECRET_KEY']
    return URLSafeTimedSerializer(secret, salt='meyer-spa-auth-v1')

def _usuario_json(usuario):
    return {'id': usuario.id, 'nombre': usuario.nombre, 'correo': usuario.correo,
            'rol': usuario.rol.nombre, 'permisos': [p.codigo for p in usuario.rol.permisos]}

def _current_user():
    token = request.headers.get('Authorization', '').removeprefix('Bearer ').strip()
    if not token:
        return None
    try:
        payload = _serializer().loads(token, max_age=60 * 60 * 8)
    except (BadSignature, SignatureExpired):
        return None
    user = db.session.get(UsuarioSistema, payload.get('uid'))
    return user if user and user.activo and user.rol.nombre not in RETIRED_ROLES else None

def require_permission(permission=None):
    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            user = _current_user()
            if not user:
                return jsonify({'error': 'Sesión ausente o vencida. Inicia sesión nuevamente.'}), 401
            if _es_administrador(user):
                return fn(*args, **kwargs)
            if permission and permission not in {p.codigo for p in user.rol.permisos}:
                return jsonify({'error': 'No tienes privilegios para realizar esta operación.'}), 403
            return fn(*args, **kwargs)
        return wrapped
    return decorator

@app.before_request
def _rbac_protect_api():
    if not request.path.startswith('/api/') or request.method == 'OPTIONS':
        return None
    publicas = {
        '/api/auth/login', '/api/auth/bootstrap-status', '/api/auth/bootstrap',
        '/api/auth/me', '/api/clientes/registro',
        '/api/auth/password-setup/request', '/api/auth/password-setup/confirm',
    }
    if request.path in publicas:
        return None
    user = _current_user()
    if not user:
        return jsonify({'error': 'Debes iniciar sesión para acceder a esta API.'}), 401
    if _es_maestro(user):
        return None
    path, method = request.path, request.method
    if path.startswith(('/api/auth/users', '/api/roles', '/api/permisos')):
        if not _es_administrador(user):
            return _deny_scope()
        return None
    if _es_administrador(user):
        return None
    if path.startswith('/api/cliente/'):
        return None  # portal del cliente: cada handler valida que la cuenta sea de un cliente
    if path.startswith('/api/campos-personalizados'):
        permission = 'configuracion.gestionar'
    elif path.startswith('/api/promociones'):
        permission = 'promociones.gestionar'
    elif 'dashboard-summary' in path:
        permission = 'dashboard.ver'
    elif '/clientes' in path:
        permission = 'clientes.gestionar' if method in ('POST', 'PUT', 'PATCH', 'DELETE') else 'clientes.ver'
    elif '/procedimientos' in path:
        permission = 'procedimientos.gestionar' if method in ('POST', 'PUT', 'PATCH', 'DELETE') else 'procedimientos.ver'
    elif '/horarios' in path or '/horario' in path:
        permission = 'horarios.gestionar' if method in ('POST', 'PUT', 'PATCH', 'DELETE') else 'horarios.ver'
    elif '/citas' in path:
        permission = 'agenda.gestionar' if method in ('POST', 'PUT', 'PATCH', 'DELETE') else 'agenda.ver'
    else:
        permission = 'configuracion.gestionar'
    codigos = {p.codigo for p in user.rol.permisos}
    if permission not in codigos and not (permission == 'horarios.ver' and 'horarios.gestionar' in codigos):
        return jsonify({'error': f'Permiso requerido: {permission}'}), 403
    return None

@app.route('/api/auth/bootstrap-status', methods=['GET'])
def auth_bootstrap_status():
    return jsonify({'needsSetup': UsuarioSistema.query.count() == 0})

@app.route('/api/auth/bootstrap', methods=['POST'])
def auth_bootstrap():
    if UsuarioSistema.query.count() > 0:
        return jsonify({'error': 'La configuración inicial ya fue completada.'}), 409
    body = _json_body() or {}
    nombre, correo, password = (body.get('nombre','').strip(), body.get('correo','').strip().lower(), body.get('password',''))
    if not nombre or not correo or len(password) < 12:
        return jsonify({'error': 'Indica nombre, correo y una contraseña de al menos 12 caracteres.'}), 400
    _seed_rbac()
    admin = Rol.query.filter_by(nombre='administrador').first()
    user = UsuarioSistema(nombre=nombre, correo=correo, password_hash=generate_password_hash(password), rol=admin)
    db.session.add(user); db.session.commit()
    token = _serializer().dumps({'uid': user.id})
    return jsonify({'token': token, 'usuario': _usuario_json(user)}), 201

@app.route('/api/clientes/registro', methods=['POST'])
def registrar_cliente_portal():
    """Registro público de clientes; no crea cuentas administrativas."""
    body = _json_body() or {}
    nombres = str(body.get('nombres', '')).strip()
    apellidos = str(body.get('apellidos', '')).strip()
    cedula = str(body.get('cedula', '')).strip()
    correo = str(body.get('correo', '')).strip().lower()
    telefono = str(body.get('telefono', '')).strip()
    password = body.get('password', '')
    if not all([nombres, apellidos, cedula, correo, password]):
        return jsonify({'error': 'Completa nombres, apellidos, documento, correo y contraseña.'}), 400
    if len(password) < 8:
        return jsonify({'error': 'La contraseña debe tener al menos 8 caracteres.'}), 400
    if Cliente.query.filter((Cliente.correo == correo) | (Cliente.cedula == cedula)).first():
        return jsonify({'error': 'Ya existe un cliente con ese correo o documento.'}), 409
    if UsuarioSistema.query.filter_by(correo=correo).first():
        return jsonify({'error': 'Ese correo ya tiene una cuenta en Meyer Spa.'}), 409
    _seed_rbac()
    rol_cliente = Rol.query.filter_by(nombre='cliente').first()
    cliente = Cliente(nombres=nombres, apellidos=apellidos, cedula=cedula,
                      correo=correo, telefono=telefono or None,
                      password_hash=generate_password_hash(password))
    cuenta = UsuarioSistema(nombre=f'{nombres} {apellidos}', correo=correo,
                            password_hash=generate_password_hash(password), rol=rol_cliente)
    db.session.add_all([cliente, cuenta])
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'No fue posible crear la cuenta: revisa que el correo y documento no estén registrados.'}), 409
    token = _serializer().dumps({'uid': cuenta.id})
    return jsonify({'mensaje': 'Cuenta de cliente creada.', 'token': token,
                    'usuario': _usuario_json(cuenta),
                    'cliente': {'id_cliente': cliente.id_cliente, 'nombres': cliente.nombres,
                                'apellidos': cliente.apellidos, 'correo': cliente.correo}}), 201


@app.route('/api/auth/login', methods=['POST'])
def auth_login():
    body = _json_body() or {}
    correo = body.get('correo', '')
    password = body.get('password', '')
    if not isinstance(correo, str) or not isinstance(password, str):
        return jsonify({'error': 'Correo o contraseña incorrectos.'}), 401
    correo = correo.strip().lower()
    user = UsuarioSistema.query.filter_by(correo=correo, activo=True).first()
    if not user or user.rol.nombre in RETIRED_ROLES or not check_password_hash(user.password_hash, password):
        return jsonify({'error': 'Correo o contraseña incorrectos.'}), 401
    return jsonify({'token': _serializer().dumps({'uid': user.id}), 'usuario': _usuario_json(user)})

@app.route('/api/auth/me', methods=['GET'])
def auth_me():
    user = _current_user()
    if not user:
        return jsonify({'error': 'Sesión ausente o vencida.'}), 401
    return jsonify(_usuario_json(user))

@app.route('/api/auth/users', methods=['GET', 'POST'])
def auth_users():
    actor = _current_user()
    if not _es_administrador(actor):
        return _deny_scope()
    if request.method == 'GET':
        query = UsuarioSistema.query.join(Rol)
        if not _es_maestro(actor):
            query = query.filter(Rol.nombre != 'super_admin')
        query = query.filter(Rol.nombre != 'especialista')
        usuarios = query.order_by(UsuarioSistema.nombre).all()
        return jsonify([
            {'id': u.id, 'nombre': u.nombre, 'correo': u.correo,
             'activo': u.activo, 'rol': u.rol.nombre}
            for u in usuarios
        ])
    body = _json_body() or {}
    nombre = str(body.get('nombre', '')).strip()
    correo = str(body.get('correo', '')).strip().lower()
    rol_id = body.get('rol_id')
    rol = db.session.get(Rol, rol_id) if type(rol_id) is int else None
    if not nombre or not correo or not rol or not _puede_asignar_rol(actor, rol):
        return jsonify({'error': 'Nombre, correo y un rol permitido son obligatorios.'}), 400
    invitacion = rol.nombre in ('auxiliar', 'cliente')
    if invitacion and not _correo_disponible():
        return jsonify({'error': 'Configura SMTP antes de registrar auxiliares o clientes.'}), 503
    password = body.get('password', '')
    if not invitacion and (not isinstance(password, str) or len(password) < 12):
        return jsonify({'error': 'La contraseña debe tener al menos 12 caracteres.'}), 400
    perfil = None
    if invitacion:
        # Se conserva la entidad de dominio necesaria para que el usuario nuevo
        # pueda consultar SUS citas y turnos desde su primera sesión.
        password = secrets.token_urlsafe(48)
        palabras = nombre.split(maxsplit=1)
        nombres = palabras[0]
        if len(palabras) < 2:
            return jsonify({'error': 'Indica nombres y apellidos para crear el perfil.'}), 400
        apellidos = palabras[1]
        telefono = str(body.get('telefono', '')).strip() or None
        if rol.nombre == 'cliente':
            cedula = str(body.get('cedula', '')).strip()
            if not cedula:
                return jsonify({'error': 'La cédula es obligatoria al crear un cliente.'}), 400
            perfil = Cliente(nombres=nombres, apellidos=apellidos,
                            cedula=cedula, correo=correo, telefono=telefono)
        else:
            cargo = str(body.get('cargo', '')).strip()
            if not cargo:
                return jsonify({'error': 'El cargo es obligatorio al crear un auxiliar.'}), 400
            perfil = Auxiliar(nombres=nombres, apellidos=apellidos,
                             correo=correo, telefono=telefono, cargo=cargo)
    password_hash = generate_password_hash(password)
    cuenta = UsuarioSistema(
        nombre=nombre, correo=correo, password_hash=password_hash,
        rol=rol, activo=not invitacion,
    )
    db.session.add(cuenta)
    if perfil is not None:
        perfil.password_hash = password_hash
        db.session.add(perfil)
    try:
        db.session.flush()
        token = _crear_token_configuracion(cuenta, habilita_activacion=True) if invitacion else None
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Ya existe un usuario con ese correo.'}), 409
    if invitacion:
        try:
            _enviar_correo_configuracion(cuenta, token)
        except (OSError, smtplib.SMTPException, RuntimeError, ValueError):
            app.logger.exception('Falló el envío de la invitación para el usuario %s', cuenta.id)
            # La cuenta nueva todavía no está activa; se puede reintentar el envío.
            return jsonify({'error': 'Cuenta creada inactiva. No fue posible enviar el enlace; configura SMTP y solicita uno nuevo.',
                            'id': cuenta.id}), 503
    return jsonify({'id': cuenta.id, 'nombre': cuenta.nombre, 'correo': cuenta.correo,
                    'rol': rol.nombre, 'invitacionEnviada': invitacion}), 201


@app.route('/api/auth/users/<int:usuario_id>', methods=['PATCH'])
def actualizar_estado_usuario(usuario_id):
    actor = _current_user()
    if not _es_administrador(actor):
        return _deny_scope()
    cuenta = db.session.get(UsuarioSistema, usuario_id)
    if cuenta is None or cuenta.rol.nombre in RETIRED_ROLES:
        return jsonify({'error': 'Usuario no encontrado.'}), 404
    if not _rol_visible_para(actor, cuenta.rol.nombre):
        return jsonify({'error': 'Usuario no encontrado.'}), 404
    if actor.id == cuenta.id:
        return jsonify({'error': 'No puedes desactivar tu propia cuenta.'}), 403
    body = _json_body()
    if body is None or type(body.get('activo')) is not bool or set(body) != {'activo'}:
        return jsonify({'error': 'Envía solamente el campo booleano activo.'}), 400
    cuenta.activo = body['activo']
    if not cuenta.activo:
        # Evita que enlaces emitidos antes de una desactivación permitan volver
        # a activar la cuenta sin intervención de un administrador.
        (TokenContrasena.query.filter_by(usuario_id=cuenta.id, usado_en=None)
         .update({'usado_en': datetime.utcnow()}, synchronize_session=False))
    resultado = _save_changes()
    if resultado is not None:
        return resultado
    return jsonify({'id': cuenta.id, 'activo': cuenta.activo})


@app.route('/api/auth/password-setup/request', methods=['POST'])
def solicitar_token_contrasena():
    body = _json_body() or {}
    correo = str(body.get('correo', '')).strip().lower()
    cuenta = UsuarioSistema.query.filter_by(correo=correo).first() if correo else None
    mensaje = {'mensaje': 'Si existe una cuenta habilitada para recuperación, recibirás un enlace de acceso.'}
    if not cuenta or not cuenta.activo or cuenta.rol.nombre in RETIRED_ROLES or not _correo_disponible():
        return jsonify(mensaje), 202
    ultimo = (TokenContrasena.query.filter_by(usuario_id=cuenta.id)
              .order_by(TokenContrasena.creado_en.desc()).first())
    if ultimo and ultimo.creado_en > datetime.utcnow() - timedelta(minutes=5):
        return jsonify(mensaje), 202
    token = _crear_token_configuracion(cuenta)
    db.session.commit()
    try:
        _enviar_correo_configuracion(cuenta, token)
    except (OSError, smtplib.SMTPException, RuntimeError, ValueError):
        app.logger.exception('No se pudo enviar enlace de recuperación')
    return jsonify(mensaje), 202


@app.route('/api/auth/users/<int:usuario_id>/invite', methods=['POST'])
def reenviar_invitacion_usuario(usuario_id):
    actor = _current_user()
    if not _es_administrador(actor):
        return _deny_scope()
    cuenta = db.session.get(UsuarioSistema, usuario_id)
    if cuenta is None or not _rol_visible_para(actor, cuenta.rol.nombre):
        return jsonify({'error': 'Usuario no encontrado.'}), 404
    if cuenta.rol.nombre not in ('auxiliar', 'cliente'):
        return jsonify({'error': 'La invitación solo corresponde a auxiliares y clientes.'}), 400
    if not _correo_disponible():
        return jsonify({'error': 'Configura SMTP antes de enviar enlaces.'}), 503
    token = _crear_token_configuracion(cuenta, habilita_activacion=not cuenta.activo)
    db.session.commit()
    try:
        _enviar_correo_configuracion(cuenta, token)
    except (OSError, smtplib.SMTPException, RuntimeError, ValueError):
        app.logger.exception('No se pudo enviar invitación para el usuario %s', cuenta.id)
        return jsonify({'error': 'No fue posible enviar la invitación.'}), 503
    return jsonify({'mensaje': 'Se envió un enlace temporal al correo registrado.'})


@app.route('/api/auth/password-setup/confirm', methods=['POST'])
def confirmar_token_contrasena():
    body = _json_body() or {}
    token = body.get('token', '')
    password = body.get('password', '')
    if not isinstance(token, str) or not isinstance(password, str) or len(password) < 12:
        return jsonify({'error': 'Token y contraseña de al menos 12 caracteres son obligatorios.'}), 400
    token_hash = hashlib.sha256(token.encode('utf-8')).hexdigest()
    registro = (TokenContrasena.query.filter_by(token_hash=token_hash, usado_en=None)
                .with_for_update().first())
    if not registro or registro.vence_en <= datetime.utcnow():
        db.session.rollback()
        return jsonify({'error': 'El enlace no es válido, ya se utilizó o venció.'}), 400
    cuenta = db.session.get(UsuarioSistema, registro.usuario_id)
    if not cuenta or cuenta.rol.nombre in RETIRED_ROLES or (
        not cuenta.activo and not registro.habilita_activacion
    ):
        db.session.rollback()
        return jsonify({'error': 'La cuenta ya no está disponible.'}), 400
    nuevo_hash = generate_password_hash(password)
    cuenta.password_hash = nuevo_hash
    if registro.habilita_activacion:
        cuenta.activo = True
    # Las entidades del portal tienen un hash propio; mantenerlas sincronizadas.
    cliente = _cliente_del_usuario(cuenta)
    auxiliar = _auxiliar_del_usuario(cuenta)
    if cliente:
        cliente.password_hash = nuevo_hash
    if auxiliar:
        auxiliar.password_hash = nuevo_hash
    registro.usado_en = datetime.utcnow()
    # Una contraseña nueva invalida también otros enlaces emitidos para esta cuenta.
    (TokenContrasena.query.filter(
        TokenContrasena.usuario_id == cuenta.id,
        TokenContrasena.id != registro.id,
        TokenContrasena.usado_en.is_(None),
    ).update({'usado_en': registro.usado_en}, synchronize_session=False))
    resultado = _save_changes()
    if resultado is not None:
        return resultado
    return jsonify({'mensaje': 'Contraseña establecida. Ya puedes iniciar sesión.'})

@app.route('/api/roles', methods=['GET','POST'])
def rbac_roles():
    if request.method == 'GET':
        return jsonify([{'id':r.id,'nombre':r.nombre,'descripcion':r.descripcion,'sistema':r.sistema,'permisos':[p.codigo for p in r.permisos]} for r in Rol.query.order_by(Rol.id).all() if _rol_visible_para(_current_user(), r.nombre)])
    body = _json_body() or {}; nombre = body.get('nombre','').strip(); descripcion = body.get('descripcion','').strip()
    codigos = body.get('permisos', [])
    if not nombre or not isinstance(codigos,list) or nombre.lower() in (set(ROLE_RANK) | RETIRED_ROLES):
        return jsonify({'error':'Nombre de rol reservado o inválido.'}), 400
    if Rol.query.filter(db.func.lower(Rol.nombre)==nombre.lower()).first(): return jsonify({'error':'Ya existe un rol con ese nombre.'}), 409
    permisos = Permiso.query.filter(Permiso.codigo.in_(codigos)).all() if codigos else []
    if len(permisos) != len(set(codigos)): return jsonify({'error':'La lista contiene permisos desconocidos.'}), 400
    rol = Rol(nombre=nombre, descripcion=descripcion, sistema=False, permisos=permisos)
    db.session.add(rol); db.session.commit()
    return jsonify({'id':rol.id,'nombre':rol.nombre,'descripcion':rol.descripcion,'sistema':rol.sistema,'permisos':[p.codigo for p in rol.permisos]}), 201

@app.route('/api/roles/<int:rol_id>', methods=['PUT','PATCH','DELETE'])
def rbac_rol_detalle(rol_id):
    rol = db.session.get(Rol, rol_id)
    if not rol or not _rol_visible_para(_current_user(), rol.nombre): return jsonify({'error':'Rol no encontrado.'}), 404
    if rol.nombre == 'super_admin' and not _es_maestro(_current_user()):
        return jsonify({'error':'Rol no encontrado.'}), 404
    if request.method == 'DELETE':
        if rol.sistema: return jsonify({'error':'Los roles del sistema no se pueden eliminar.'}), 400
        if UsuarioSistema.query.filter_by(rol_id=rol.id).first(): return jsonify({'error':'Reasigna los usuarios antes de eliminar este rol.'}), 409
        db.session.delete(rol); db.session.commit(); return jsonify({'ok':True})
    body = _json_body() or {}
    if rol.nombre in ('administrador', 'super_admin') and 'permisos' in body:
        return jsonify({'error':'El rol administrador conserva todos los permisos.'}), 400
    if 'nombre' in body:
        if rol.sistema:
            return jsonify({'error':'Los roles del sistema no pueden renombrarse.'}), 403
        nombre = body['nombre'].strip()
        if nombre.lower() in (set(ROLE_RANK) | RETIRED_ROLES):
            return jsonify({'error':'Nombre de rol reservado.'}), 400
        other = Rol.query.filter(db.func.lower(Rol.nombre)==nombre.lower(), Rol.id != rol.id).first()
        if not nombre or other: return jsonify({'error':'Nombre vacío o ya utilizado.'}), 409
        rol.nombre = nombre
    if 'descripcion' in body: rol.descripcion = body['descripcion'].strip()
    if 'permisos' in body:
        codigos = body['permisos']
        if not isinstance(codigos,list): return jsonify({'error':'Permisos debe ser una lista.'}), 400
        permisos = Permiso.query.filter(Permiso.codigo.in_(codigos)).all() if codigos else []
        if len(permisos) != len(set(codigos)): return jsonify({'error':'Hay permisos desconocidos.'}), 400
        rol.permisos = permisos
    db.session.commit()
    return jsonify({'id':rol.id,'nombre':rol.nombre,'descripcion':rol.descripcion,'sistema':rol.sistema,'permisos':[p.codigo for p in rol.permisos]})

@app.route('/api/permisos', methods=['GET'])
def rbac_permisos():
    return jsonify([{'codigo':p.codigo,'modulo':p.modulo,'descripcion':p.descripcion} for p in Permiso.query.order_by(Permiso.modulo,Permiso.codigo).all()])

def _seed_rbac():
    for codigo, modulo, descripcion in PERMISOS_RBAC:
        if not Permiso.query.filter_by(codigo=codigo).first():
            db.session.add(Permiso(codigo=codigo, modulo=modulo, descripcion=descripcion))
    db.session.flush()
    descripciones = {
        'administrador': 'Control operativo del sistema',
        'auxiliar': 'Atención y operación diaria',
        'cliente': 'Acceso a sus citas y perfil',
        'super_admin': 'Administración maestra del sistema',
    }
    for nombre, codigos in ROLE_DEFAULTS.items():
        rol = Rol.query.filter_by(nombre=nombre).first()
        if not rol:
            rol = Rol(nombre=nombre, descripcion=descripciones[nombre], sistema=True)
            db.session.add(rol)
            db.session.flush()
        if not rol.permisos:
            rol.permisos = Permiso.query.filter(Permiso.codigo.in_(codigos)).all()
        elif nombre in ('administrador', 'super_admin'):
            # Conservar configuraciones existentes y agregar solo permisos nuevos.
            actuales = {p.codigo for p in rol.permisos}
            faltantes = Permiso.query.filter(Permiso.codigo.in_(set(codigos) - actuales)).all()
            rol.permisos.extend(faltantes)
    # El rol especialista histórico queda sin nuevos permisos; se bloquea su login
    # y se omite de listados. Nunca se eliminan usuarios ni FK existentes.
    db.session.commit()

# Crea todas las tablas y carga roles/permisos al iniciar la API.
def _initialize_rbac():
    db.create_all()
    _seed_rbac()

def _promocion_admin_json(p):
    return {
        "id": p.id_promocion, "titulo": p.titulo, "descripcion": p.descripcion,
        "descuentoPorcentaje": float(p.descuento_porcentaje) if p.descuento_porcentaje is not None else None,
        "precioPaquete": float(p.precio_paquete) if p.precio_paquete is not None else None,
        "vigenteDesde": p.vigente_desde.isoformat() if p.vigente_desde else None,
        "vigenteHasta": p.vigente_hasta.isoformat() if p.vigente_hasta else None,
        "bannerUrl": p.banner_url, "activa": bool(p.activa),
    }


def _datos_promocion(body, parcial=False):
    """Valida el cuerpo de una promoción. Devuelve (datos, mensaje_de_error)."""
    datos = {}
    if 'titulo' in body or not parcial:
        titulo = (body.get('titulo') or '').strip()
        if not titulo:
            return None, 'El título es obligatorio.'
        datos['titulo'] = titulo[:150]
    if 'descripcion' in body:
        datos['descripcion'] = (body.get('descripcion') or '').strip() or None
    for clave, columna, tope in (('descuentoPorcentaje', 'descuento_porcentaje', 100), ('precioPaquete', 'precio_paquete', None)):
        if clave in body:
            valor = body.get(clave)
            if valor in (None, ''):
                datos[columna] = None
                continue
            try:
                numero = float(valor)
            except (TypeError, ValueError):
                return None, f'{clave} debe ser un número.'
            if numero < 0 or (tope is not None and numero > tope):
                return None, f'{clave} no es válido.'
            datos[columna] = numero
    for clave, columna in (('vigenteDesde', 'vigente_desde'), ('vigenteHasta', 'vigente_hasta')):
        if clave in body:
            try:
                datos[columna] = date.fromisoformat(body[clave]) if body[clave] else None
            except (TypeError, ValueError):
                return None, f'{clave} debe tener formato AAAA-MM-DD.'
    if 'bannerUrl' in body:
        datos['banner_url'] = (body.get('bannerUrl') or '').strip()[:255] or None
    if 'activa' in body:
        datos['activa'] = bool(body.get('activa'))
    return datos, None


@app.route('/api/promociones', methods=['GET', 'POST'])
@require_permission('promociones.gestionar')
def promociones_admin():
    if request.method == 'GET':
        return jsonify([_promocion_admin_json(p) for p in Promocion.query.order_by(Promocion.id_promocion.desc()).all()])
    datos, error = _datos_promocion(_json_body() or {})
    if error:
        return jsonify({'error': error}), 400
    if datos.get('vigente_desde') and datos.get('vigente_hasta') and datos['vigente_hasta'] < datos['vigente_desde']:
        return jsonify({'error': 'La fecha final no puede ser anterior a la inicial.'}), 400
    promo = Promocion(activa=datos.pop('activa', True), **datos)
    db.session.add(promo)
    resultado = _save_changes()
    if resultado:
        return resultado
    return jsonify(_promocion_admin_json(promo)), 201


@app.route('/api/promociones/<int:promo_id>', methods=['GET', 'PATCH', 'PUT'])
@require_permission('promociones.gestionar')
def promocion_admin(promo_id):
    promo = db.session.get(Promocion, promo_id)
    if not promo:
        return jsonify({'error': 'Promoción no encontrada.'}), 404
    if request.method == 'GET':
        return jsonify(_promocion_admin_json(promo))
    datos, error = _datos_promocion(_json_body() or {}, parcial=True)
    if error:
        return jsonify({'error': error}), 400
    desde = datos.get('vigente_desde', promo.vigente_desde)
    hasta = datos.get('vigente_hasta', promo.vigente_hasta)
    if desde and hasta and hasta < desde:
        return jsonify({'error': 'La fecha final no puede ser anterior a la inicial.'}), 400
    for columna, valor in datos.items():
        setattr(promo, columna, valor)
    resultado = _save_changes()
    if resultado:
        return resultado
    return jsonify(_promocion_admin_json(promo))


@app.route('/api/campos-personalizados', methods=['GET', 'POST'])
@require_permission('configuracion.gestionar')
def campos_personalizados():
    modulos_validos = {'usuarios', 'citas', 'procedimientos'}
    if request.method == 'GET':
        modulo = request.args.get('modulo')
        query = CampoPersonalizado.query
        if modulo:
            if modulo not in modulos_validos:
                return jsonify({'error': 'Módulo no válido.'}), 400
            query = query.filter_by(modulo=modulo)
        return jsonify([{
            'id': c.id, 'modulo': c.modulo, 'nombre': c.nombre,
            'etiqueta': c.etiqueta, 'tipo': c.tipo,
            'opciones': __import__('json').loads(c.opciones or '[]'),
            'obligatorio': c.obligatorio, 'activo': c.activo
        } for c in query.order_by(CampoPersonalizado.id).all()])
    body = _json_body() or {}
    modulo, nombre = body.get('modulo', ''), body.get('nombre', '').strip()
    etiqueta, tipo = body.get('etiqueta', '').strip(), body.get('tipo', 'texto')
    tipos_validos = {'texto', 'numero', 'fecha', 'lista', 'casilla', 'correo', 'telefono'}
    opciones = body.get('opciones', [])
    if modulo not in modulos_validos or not nombre or not etiqueta or tipo not in tipos_validos:
        return jsonify({'error': 'Completa módulo, nombre, etiqueta y un tipo válido.'}), 400
    if not isinstance(opciones, list) or any(not isinstance(x, str) for x in opciones):
        return jsonify({'error': 'Las opciones deben ser una lista de textos.'}), 400
    if tipo == 'lista' and not opciones:
        return jsonify({'error': 'Añade al menos una opción para la lista desplegable.'}), 400
    if CampoPersonalizado.query.filter_by(modulo=modulo, nombre=nombre).first():
        return jsonify({'error': 'Ya existe un campo con ese nombre en este módulo.'}), 409
    campo = CampoPersonalizado(modulo=modulo, nombre=nombre, etiqueta=etiqueta, tipo=tipo,
        opciones=__import__('json').dumps(opciones, ensure_ascii=False),
        obligatorio=bool(body.get('obligatorio', False)), activo=True)
    db.session.add(campo); db.session.commit()
    return jsonify({'id': campo.id, 'modulo': campo.modulo, 'nombre': campo.nombre,
        'etiqueta': campo.etiqueta, 'tipo': campo.tipo, 'opciones': opciones,
        'obligatorio': campo.obligatorio, 'activo': campo.activo}), 201

@app.route('/api/campos-personalizados/<int:campo_id>', methods=['PATCH', 'DELETE'])
@require_permission('configuracion.gestionar')
def campo_personalizado_detalle(campo_id):
    campo = db.session.get(CampoPersonalizado, campo_id)
    if not campo:
        return jsonify({'error': 'Campo no encontrado.'}), 404
    if request.method == 'DELETE':
        db.session.delete(campo); db.session.commit()
        return jsonify({'ok': True})
    body = _json_body() or {}
    if 'etiqueta' in body:
        etiqueta = str(body['etiqueta']).strip()
        if not etiqueta: return jsonify({'error': 'La etiqueta no puede estar vacía.'}), 400
        campo.etiqueta = etiqueta
    if 'obligatorio' in body: campo.obligatorio = bool(body['obligatorio'])
    if 'activo' in body: campo.activo = bool(body['activo'])
    db.session.commit()
    return jsonify({'id': campo.id, 'modulo': campo.modulo, 'nombre': campo.nombre,
        'etiqueta': campo.etiqueta, 'tipo': campo.tipo,
        'opciones': __import__('json').loads(campo.opciones or '[]'),
        'obligatorio': campo.obligatorio, 'activo': campo.activo})


# =============================================================================
# 4. ARRANQUE AUTOMÁTICO: crea la base, las tablas, los roles y el admin inicial
# =============================================================================

def _crear_base_si_no_existe():
    """Crea la base de datos en MySQL/XAMPP si todavía no existe."""
    url = make_url(app.config['SQLALCHEMY_DATABASE_URI'])
    if not url.drivername.startswith('mysql'):
        return
    con = pymysql.connect(host=url.host or 'localhost', port=url.port or 3306,
                        user=url.username or 'root', password=url.password or '')
    try:
        with con.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{url.database}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        con.commit()
    finally:
        con.close()


def _crear_admin_inicial():
    """Crea el primer administrador si no hay usuarios y se definieron las variables."""
    correo = os.environ.get('MEYER_ADMIN_EMAIL', '').strip().lower()
    password = os.environ.get('MEYER_ADMIN_PASSWORD', '')
    if not correo or len(password) < 12 or UsuarioSistema.query.count() > 0:
        return
    rol = Rol.query.filter_by(nombre='administrador').first()
    db.session.add(UsuarioSistema(
        nombre='Administrador', correo=correo,
        password_hash=generate_password_hash(password), rol=rol,
    ))
    db.session.commit()
    app.logger.info('Administrador inicial creado: %s', correo)


if __name__ == '__main__':
    _crear_base_si_no_existe()
    with app.app_context():
        _initialize_rbac()      # crea todas las tablas y carga roles y permisos
        _crear_admin_inicial()
    app.run(debug=os.environ.get('MEYER_DEBUG', '0') == '1', port=5001)