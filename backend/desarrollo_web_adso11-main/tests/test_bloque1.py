"""Pruebas de seguridad de Bloque 1 (sin MySQL, usando SQLite de memoria)."""
import os
import unittest
from datetime import date, datetime, time
from unittest.mock import patch

os.environ['MEYER_DATABASE_URI'] = 'sqlite:///:memory:'
import app as spa
from werkzeug.security import check_password_hash, generate_password_hash


class SeguridadBloque1Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spa.app.config.update(TESTING=True)

    def setUp(self):
        self.app = spa.app.test_client()
        with spa.app.app_context():
            spa.db.drop_all()
            spa.db.create_all()
            spa._seed_rbac()
            rol_admin = spa.Rol.query.filter_by(nombre='administrador').one()
            rol_master = spa.Rol.query.filter_by(nombre='super_admin').one()
            rol_aux = spa.Rol.query.filter_by(nombre='auxiliar').one()
            rol_cliente = spa.Rol.query.filter_by(nombre='cliente').one()
            rol_retirado = spa.Rol(nombre='especialista', descripcion='Histórico', sistema=True)
            spa.db.session.add(rol_retirado)
            spa.db.session.flush()
            self.usuarios = {}
            for nombre, rol in [('admin', rol_admin), ('master', rol_master),
                                ('aux', rol_aux), ('client', rol_cliente), ('old', rol_retirado)]:
                usuario = spa.UsuarioSistema(
                    nombre=nombre, correo=f'{nombre}@meyer.test',
                    password_hash=generate_password_hash('Prueba-Meyer-Segura-2026'),
                    activo=True, rol=rol,
                )
                spa.db.session.add(usuario)
                spa.db.session.flush()
                self.usuarios[nombre] = usuario.id
            spa.db.session.commit()

    def headers(self, nombre):
        with spa.app.app_context():
            token = spa._serializer().dumps({'uid': self.usuarios[nombre]})
        return {'Authorization': f'Bearer {token}'}

    def test_admin_no_ve_superadmin_en_usuarios_ni_roles(self):
        usuarios = self.app.get('/api/auth/users', headers=self.headers('admin'))
        self.assertEqual(usuarios.status_code, 200)
        roles = {usuario['rol'] for usuario in usuarios.json}
        self.assertNotIn('super_admin', roles)
        self.assertNotIn('especialista', roles)
        roles_lista = self.app.get('/api/roles', headers=self.headers('admin'))
        self.assertEqual(roles_lista.status_code, 200)
        self.assertNotIn('super_admin', [rol['nombre'] for rol in roles_lista.json])
        self.assertNotIn('especialista', [rol['nombre'] for rol in roles_lista.json])

    def test_superadmin_puede_ver_sus_cuentas(self):
        respuesta = self.app.get('/api/auth/users', headers=self.headers('master'))
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('super_admin', [user['rol'] for user in respuesta.json])

    def test_administrador_no_puede_asignar_rol_maestro(self):
        with spa.app.app_context():
            id_maestro = spa.Rol.query.filter_by(nombre='super_admin').one().id
        respuesta = self.app.post('/api/auth/users', headers=self.headers('admin'), json={
            'nombre': 'Intruso', 'correo': 'intruso@meyer.test',
            'rol_id': id_maestro, 'password': 'Prueba-Meyer-Segura-2026',
        })
        self.assertEqual(respuesta.status_code, 400)

    def test_rol_especialista_no_puede_iniciar_sesion(self):
        respuesta = self.app.get('/api/clientes', headers=self.headers('old'))
        self.assertEqual(respuesta.status_code, 401)

    def test_auxiliar_no_accede_a_gestion_de_roles(self):
        self.assertEqual(self.app.get('/api/roles', headers=self.headers('aux')).status_code, 403)

    def test_horarios_lectura_independiente_de_edicion(self):
        with spa.app.app_context():
            rol_aux = spa.Rol.query.filter_by(nombre='auxiliar').one()
            permiso = spa.Permiso.query.filter_by(codigo='horarios.ver').one()
            rol_aux.permisos.append(permiso)
            spa.db.session.commit()
        lectura = self.app.get('/api/horarios', headers=self.headers('aux'))
        self.assertEqual(lectura.status_code, 403)  # Sin perfil auxiliar vinculado: no filtrar por otro.
        escritura = self.app.patch('/api/horarios/1', headers=self.headers('aux'), json={'turno': 'Tarde'})
        self.assertEqual(escritura.status_code, 403)

    def test_token_hash_solo_un_uso(self):
        with spa.app.app_context():
            cuenta = spa.db.session.get(spa.UsuarioSistema, self.usuarios['client'])
            raw = spa._crear_token_configuracion(cuenta)
            spa.db.session.commit()
            digest = spa.TokenContrasena.query.first().token_hash
            self.assertNotEqual(raw, digest)
            self.assertEqual(len(digest), 64)
        data = {'token': raw, 'password': 'Clave-Nueva-Segura-2026'}
        first = self.app.post('/api/auth/password-setup/confirm', json=data)
        self.assertEqual(first.status_code, 200)
        repeated = self.app.post('/api/auth/password-setup/confirm', json=data)
        self.assertEqual(repeated.status_code, 400)
        with spa.app.app_context():
            cuenta = spa.db.session.get(spa.UsuarioSistema, self.usuarios['client'])
            self.assertTrue(check_password_hash(cuenta.password_hash, data['password']))
            self.assertNotEqual(cuenta.password_hash, data['password'])

    def test_admin_puede_desactivar_usuarios_pero_no_superadmin(self):
        response = self.app.patch(f"/api/auth/users/{self.usuarios['aux']}",
                                  headers=self.headers('admin'), json={'activo': False})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json['activo'])
        response = self.app.patch(f"/api/auth/users/{self.usuarios['master']}",
                                  headers=self.headers('admin'), json={'activo': False})
        self.assertEqual(response.status_code, 404)

    def test_cuenta_desactivada_no_reactiva_con_enlace_anterior(self):
        with spa.app.app_context():
            cuenta = spa.db.session.get(spa.UsuarioSistema, self.usuarios['client'])
            token = spa._crear_token_configuracion(cuenta, habilita_activacion=True)
            spa.db.session.commit()
        respuesta = self.app.patch(
            f"/api/auth/users/{self.usuarios['client']}",
            headers=self.headers('admin'), json={'activo': False},
        )
        self.assertEqual(respuesta.status_code, 200)
        recuperar = self.app.post('/api/auth/password-setup/confirm', json={
            'token': token, 'password': 'Clave-Segura-Revalidada-2026',
        })
        self.assertEqual(recuperar.status_code, 400)
        with spa.app.app_context():
            cuenta = spa.db.session.get(spa.UsuarioSistema, self.usuarios['client'])
            self.assertFalse(cuenta.activo)

    def test_registrar_cliente_crea_perfil_y_enlace_no_reversible(self):
        with spa.app.app_context():
            rol = spa.Rol.query.filter_by(nombre='cliente').one()
            rol_id = rol.id
        with patch.object(spa, '_correo_disponible', return_value=True), \
             patch.object(spa, '_enviar_correo_configuracion') as enviar:
            respuesta = self.app.post('/api/auth/users', headers=self.headers('admin'), json={
                'nombre': 'Laura Rodríguez', 'correo': 'laura@meyer.test',
                'rol_id': rol_id, 'cedula': 'CC-987654', 'telefono': '3001234567',
            })
            self.assertEqual(respuesta.status_code, 201)
            enviar.assert_called_once()
        with spa.app.app_context():
            cuenta = spa.UsuarioSistema.query.filter_by(correo='laura@meyer.test').one()
            cliente = spa.Cliente.query.filter_by(correo='laura@meyer.test').one()
            self.assertFalse(cuenta.activo)
            self.assertEqual(cliente.cedula, 'CC-987654')
            self.assertEqual(cliente.password_hash, cuenta.password_hash)
            self.assertEqual(spa.TokenContrasena.query.filter_by(usuario_id=cuenta.id).count(), 1)

    def test_api_no_expone_sin_autenticacion(self):
        self.assertEqual(self.app.get('/api/auth/users').status_code, 401)
        self.assertEqual(self.app.get('/api/horarios').status_code, 401)


if __name__ == '__main__':
    unittest.main()
