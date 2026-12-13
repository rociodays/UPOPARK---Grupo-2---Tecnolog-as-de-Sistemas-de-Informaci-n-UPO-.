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