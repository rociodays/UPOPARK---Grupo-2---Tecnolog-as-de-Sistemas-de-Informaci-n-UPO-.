import json
from markupsafe import escape
from odoo import fields, http
from odoo.http import request
from werkzeug.exceptions import Forbidden


class MantenimientoController(http.Controller):
    """Consultas de mantenimiento con el usuario y los permisos de la sesión."""

    def _comprobar_permiso(self):
        if not request.env.user.has_group('upopark.group_mantenimiento_agent'):
            raise Forbidden()

    @http.route('/upopark/mantenimiento/incidencias', type='http', auth='user', methods=['GET'], website=False)
    def incidencias_web(self, **kw):
        self._comprobar_permiso()
        incidencias = request.env['upopark.incidencia'].search([], limit=100)
        filas = ''.join(
            f'<tr><td>{escape(i.strReferencia)}</td><td>{escape(i.strAsunto)}</td>'
            f'<td>{escape(i.tipo_incidencia_id.display_name)}</td>'
            f'<td>{escape(i.estado_incidencia_id.display_name)}</td><td>{i.iNumeroOrdenes}</td></tr>'
            for i in incidencias
        )
        return (
            '<h2>Incidencias de mantenimiento - UpoPark</h2><p>Últimos 100 registros como máximo.</p>'
            '<table border="1" cellpadding="8" style="border-collapse:collapse;font-family:sans-serif;">'
            '<tr><th>Referencia</th><th>Asunto</th><th>Tipo</th><th>Estado</th><th>Órdenes</th></tr>'
            + (filas or '<tr><td colspan="5">No hay incidencias</td></tr>') + '</table>'
        )

    @http.route('/upopark/mantenimiento/indisponibilidades', type='http', auth='user', methods=['GET'], website=False)
    def indisponibilidades_web(self, **kw):
        self._comprobar_permiso()
        ahora = fields.Datetime.now()
        registros = request.env['upopark.indisponibilidad'].search([
            ('dtInicio', '<=', ahora), '|', ('dtFin', '=', False), ('dtFin', '>', ahora)
        ], limit=100)
        filas = ''.join(
            f'<tr><td>{escape(i.strReferencia)}</td><td>{escape(i.recurso_id.display_name)}</td>'
            f'<td>{escape(i.strMotivo)}</td><td>{escape(fields.Datetime.to_string(i.dtInicio))}</td>'
            f'<td>{escape(fields.Datetime.to_string(i.dtFin) if i.dtFin else "Sin fecha de fin")}</td></tr>'
            for i in registros
        )
        return (
            '<h2>Recursos fuera de servicio - UpoPark</h2><p>Hasta 100 intervalos vigentes. Horas UTC.</p>'
            '<table border="1" cellpadding="8" style="border-collapse:collapse;font-family:sans-serif;">'
            '<tr><th>Referencia</th><th>Recurso</th><th>Motivo</th><th>Inicio</th><th>Fin</th></tr>'
            + (filas or '<tr><td colspan="5">No hay indisponibilidades vigentes</td></tr>') + '</table>'
        )

    @http.route('/upopark/api/mantenimiento/inspecciones', type='http', auth='user', methods=['GET'], website=False)
    def inspecciones_json(self, **kw):
        self._comprobar_permiso()
        inspecciones = request.env['upopark.inspeccion'].search([], limit=100)
        datos = [{
            'referencia': i.strReferencia,
            'orden': i.orden_trabajo_id.strReferencia,
            'fecha': fields.Date.to_string(i.dateFechaInspeccion) if i.dateFechaInspeccion else None,
            'resultado': i.resultado_id.strNombre or None,
            'conformidad': i.fPorcentajeConformidad,
            'puntos': i.iNumeroPuntos,
            'pendientes': i.iPuntosPendientes,
        } for i in inspecciones]
        return request.make_response(json.dumps(datos, ensure_ascii=False), headers=[
            ('Content-Type', 'application/json; charset=utf-8'), ('Cache-Control', 'no-store'),
        ])
