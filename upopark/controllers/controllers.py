import json
from odoo import http
from odoo.http import request

class UpoParkController(http.Controller):
    @http.route('/upopark/disponibilidad', type='http', auth='public', website=False)
    def disponibilidad_parking(self, **kw):
        aparcamientos = request.env['upopark.aparcamiento'].sudo().search([('activo', '=', True)])
        filas = ''
        for apk in aparcamientos:
            libres = len(apk.aparcamiento_plaza.filtered(lambda p: p.plaza_estado_plaza.estado.lower() == 'libre'))
            filas += f"<tr><td>{apk.nombre}</td><td>{apk.capacidad}</td><td>{libres}</td></tr>"
        return (
            "<h2>Disponibilidad en Tiempo Real - UpoPark</h2>"
            "<table border='1' cellpadding='6'><tr><th>Parking</th><th>Capacidad</th><th>Plazas Libres</th></tr>"
            f"{filas}</table>"
        )

    @http.route('/upopark/api/plazas', type='http', auth='public', methods=['GET'], csrf=False)
    def api_plazas_json(self, **kw):
        plazas = request.env['upopark.plaza'].sudo().search([])
        resultado = [{
            'codigo': p.codigo,
            'aparcamiento': p.plaza_aparcamiento.nombre,
            'tipo': p.tipo_plaza_id.nombre,
            'estado': p.plaza_estado_plaza.estado,
        } for p in plazas]
        return request.make_response(
            json.dumps(resultado, ensure_ascii=False),
            headers=[('Content-Type', 'application/json; charset=utf-8')]
        )

    @http.route('/upopark/cargo/<string:referencia>', type='http', auth='user', website=False)
    def detalle_cargo(self, referencia, **kw):
        cargo = request.env['upopark.cargo'].sudo().search([('referencia', '=', referencia.upper())], limit=1)
        if not cargo:
            return "<h3>Cargo no encontrado</h3>"
        return (
            f"<h2>Detalle de Cargo {cargo.referencia}</h2>"
            f"<p><b>Titular:</b> {cargo.contacto_id.nombre}</p>"
            f"<p><b>Importe:</b> {cargo.importe} €</p>"
            f"<p><b>Estado:</b> {cargo.estado_cargo_id.estado}</p>"
        )

    @http.route('/upopark/estancias/activas', type='http', auth='user', website=False)
    def estancias_activas_web(self, **kw):
        estancias = request.env['upopark.estancia'].sudo().search([('salida', '=', False)])
        filas = ''.join(
            f"<tr><td>{e.referencia}</td><td>{e.entrada}</td>"
            f"<td>{e.conector_id.name or '-'}</td><td>{e.cargo_id.referencia}</td>"
            f"<td>{e.obtener_minutos_estancia()} min</td></tr>"
            for e in estancias
        )
        return (
            "<h2>Estancias Activas en Campus — UpoPark</h2>"
            "<table border='1' cellpadding='6'>"
            "<tr><th>Referencia</th><th>Entrada</th><th>Conector</th><th>Cargo</th><th>Duración</th></tr>"
            f"{filas or '<tr><td colspan=\"5\">No hay estancias activas</td></tr>'}</table>"
        )

    @http.route('/upopark/estaciones', type='http', auth='public', website=False)
    def estado_estaciones_ev(self, **kw):
        estaciones = request.env['upopark.estacion_recarga'].sudo().search([])
        filas = ''
        for est in estaciones:
            color = '#198754' if est.estado == 'operativa' else '#dc3545'
            filas += (
                f"<tr>"
                f"<td><b>{est.name}</b></td>"
                f"<td style='color:{color}; font-weight:bold;'>{est.estado.upper()}</td>"
                f"<td>{est.num_conectores}</td>"
                f"<td>{est.potencia_total_kw} kW</td>"
                f"</tr>"
            )
        return (
            "<h2>Estado de Estaciones de Recarga EV - UpoPark</h2>"
            "<table border='1' cellpadding='8' style='border-collapse:collapse; font-family:sans-serif;'>"
            "<tr style='background:#f1f3f5;'><th>Estación</th><th>Estado</th><th>Conectores</th><th>Potencia Total</th></tr>"
            f"{filas or '<tr><td colspan=\"4\">No hay estaciones registradas</td></tr>'}</table>"
        )

    @http.route('/upopark/api/tarifas', type='http', auth='public', methods=['GET'], csrf=False)
    def api_tarifas_json(self, **kw):
        tarifas = request.env['upopark.tarifa'].sudo().search([])
        datos = [{
            'id': t.id,
            'nombre': t.name,
            'precio_kw': t.precio_kw,
            'precio_minuto': t.precio_minuto,
            'moneda': t.moneda_id.name or 'EUR',
            'cargos_aplicados': t.num_cargos_aplicados,
            'total_facturado': t.total_facturado,
        } for t in tarifas]
        return request.make_response(
            json.dumps(datos, ensure_ascii=False),
            headers=[('Content-Type', 'application/json; charset=utf-8')]
        )

    @http.route('/upopark/usuario/<string:dni>', type='http', auth='user', website=False)
    def ficha_usuario_web(self, dni, **kw):
        usuario = request.env['upopark.usuario'].sudo().search([('dni', '=', dni.strip().upper())], limit=1)
        if not usuario:
            return f"<h3>No se encontró ningún usuario con DNI {dni}</h3>"
        return (
            f"<h2>Portal de Usuario UpoPark</h2>"
            f"<p><b>Nombre:</b> {usuario.name} ({usuario.dni})</p>"
            f"<p><b>Email:</b> {usuario.email}</p>"
            f"<p><b>Organización:</b> {usuario.organizacion_id.name or 'Sin organización'}</p>"
            f"<p><b>Permisos vinculados:</b> {usuario.num_permisos} | "
            f"<b>Sesiones EV:</b> {usuario.num_sesiones} ({usuario.total_kw_consumidos} kW)</p>"
        )

    @http.route('/upopark/api/puntos-acceso', type='http', auth='public', methods=['GET'], csrf=False)
    def api_puntos_acceso_json(self, **kw):
        puntos = request.env['upopark.punto_acceso'].sudo().search([])
        datos = [{
            'codigo': pa.name,
            'ubicacion': pa.ubicacion,
            'tipo': pa.tipo,
            'estado': pa.estado_punto_acceso_id.name or 'Sin estado',
            'permisos_activos': pa.num_permisos,
        } for pa in puntos]
        return request.make_response(
            json.dumps(datos, ensure_ascii=False),
            headers=[('Content-Type', 'application/json; charset=utf-8')]
        )

    @http.route('/upopark/calendario-campus', type='http', auth='public', website=False)
    def calendario_institucional_campus(self, **kw):
        festivos = request.env['upopark.festivo'].sudo().search([])
        eventos = request.env['upopark.evento_campus'].sudo().search([])
        filas_festivos = ''.join(
            f"<tr><td><b>{f.display_name}</b></td><td>{getattr(f, 'fecha', '-')}</td><td>Festivo Oficial</td></tr>"
            for f in festivos
        )
        filas_eventos = ''.join(
            f"<tr><td><b>{e.nombre}</b></td><td>{e.fecha_inicio}</td><td>Evento Campus ({e.duracion_horas:.1f} h)</td></tr>"
            for e in eventos
        )
        filas = filas_festivos + filas_eventos
        return (
            "<h2>Calendario de Festivos y Eventos del Campus - UpoPark</h2>"
            "<table border='1' cellpadding='8' style='border-collapse:collapse; font-family:sans-serif;'>"
            "<tr style='background:#f1f3f5;'><th>Denominación</th><th>Fecha</th><th>Categoría</th></tr>"
            f"{filas or '<tr><td colspan="3">No hay festivos ni eventos registrados</td></tr>'}</table>"
        )

    @http.route('/upopark/api/sanciones', type='http', auth='public', methods=['GET'], csrf=False)
    def api_sanciones_json(self, **kw):
        sanciones = request.env['upopark.sancion'].sudo().search([])
        datos = [{
            'id': s.id,
            'codigo': s.name,
            'fecha': str(getattr(s, 'fecha', '')),
            'usuario': s.usuario_id.name if getattr(s, 'usuario_id', False) else None,
            'infraccion': s.tipo_infraccion_id.name if getattr(s, 'tipo_infraccion_id', False) else None,
            'tipo_sancion': s.tipo_sancion_id.name if getattr(s, 'tipo_sancion_id', False) else None,
            'importe': getattr(s, 'importe', 0.0),
            'estado': getattr(s, 'estado', 'pendiente'),
        } for s in sanciones]
        return request.make_response(
            json.dumps(datos, ensure_ascii=False),
            headers=[('Content-Type', 'application/json; charset=utf-8')]
        )

    @http.route('/upopark/api/descuentos', type='http', auth='public', methods=['GET'], csrf=False)
    def api_descuentos_json(self, **kw):
        tipos = request.env['upopark.tipo_descuento'].sudo().search([])
        datos = [{
            'id': td.id,
            'nombre': td.name,
            'porcentaje': getattr(td, 'porcentaje', 0.0),
            'descripcion': getattr(td, 'descripcion', '') or '',
        } for td in tipos]
        return request.make_response(
            json.dumps(datos, ensure_ascii=False),
            headers=[('Content-Type', 'application/json; charset=utf-8')]
        )
    @http.route('/upopark/api/tickets', type='http', auth='public', methods=['GET'], csrf=False)
    def api_tickets_json(self, **kw):
        tickets = request.env['upopark.ticket_soporte'].sudo().search([])
        resultado = [{
            'referencia': t.referencia,
            'asunto': t.asunto,
            'prioridad': t.prioridad_id.nombre if t.prioridad_id else False,
            'num_mensajes': t.num_mensajes,
        } for t in tickets]
        return request.make_response(
            json.dumps(resultado, ensure_ascii=False),
            headers=[('Content-Type', 'application/json; charset=utf-8')]
        )

    @http.route('/upopark/api/sensores', type='http', auth='public', methods=['GET'], csrf=False)
    def api_sensores_json(self, **kw):
        sensores = request.env['upopark.sensor_ocupacion'].sudo().search([])
        resultado = [{
            'codigo_externo': s.cod_ext,
            'estado': s.estado_sensor_id.nombre if s.estado_sensor_id else False,
            'dias_inactivo': s.dias_inactivo,
            'estancia': s.estancia_id.referencia if s.estancia_id else False,
        } for s in sensores]
        return request.make_response(
            json.dumps(resultado, ensure_ascii=False),
            headers=[('Content-Type', 'application/json; charset=utf-8')]
        )

    @http.route('/upopark/panel_soporte', type='http', auth='user', website=False)
    def panel_soporte_html(self, **kw):
        tickets = request.env['upopark.ticket_soporte'].sudo().search([], limit=10)
        filas = ''.join(
            f"<tr><td>{t.referencia}</td><td>{t.asunto}</td>"
            f"<td>{t.prioridad_id.nombre or '-'}</td><td>{t.num_mensajes}</td></tr>"
            for t in tickets
        )
        return (
            "<h2>Panel de Soporte - UPOPARK</h2>"
            "<table border='1' cellpadding='6'>"
            "<tr><th>Referencia</th><th>Asunto</th><th>Prioridad</th><th>Nº Mensajes</th></tr>"
            f"{filas or '<tr><td colspan=\"4\">No hay tickets registrados</td></tr>'}</table>"
        )

    @http.route('/upopark/pagos/metodos/<string:dni>', type='http', auth='user', website=False)
    def metodos_pago_usuario(self, dni, **kw):
        usuario = request.env['upopark.usuario'].sudo().search([('dni', '=', dni.strip().upper())], limit=1)
        if not usuario:
            return f"<h3>No existe ningún usuario registrado con DNI {dni}</h3>"
        metodos = request.env['upopark.metodo_pago'].sudo().search([('usuario_id', '=', usuario.id)])
        plazos = request.env['upopark.plazo_pago'].sudo().search([])
        lista_metodos = ''.join(
            f"<li><b>{m.name}</b> — Entidad: {m.entidad_bancaria_id.name if getattr(m, 'entidad_bancaria_id', False) else 'N/A'}</li>"
            for m in metodos
        )
        lista_plazos = ''.join(
            f"<li>{p.name} ({getattr(p, 'dias', 0)} días)</li>"
            for p in plazos
        )
        return (
            f"<h2>Métodos y Plazos de Pago - {usuario.name} ({usuario.dni})</h2>"
            f"<h4>Métodos Vinculados</h4><ul>{lista_metodos or '<li>Sin métodos de pago asociados</li>'}</ul>"
            f"<h4>Plazos de Pago Disponibles</h4><ul>{lista_plazos or '<li>Sin plazos configurados</li>'}</ul>"
        )
