from odoo import api, fields, models
from odoo.exceptions import AccessError, ValidationError


class Inspeccion(models.Model):
    _name = 'upopark.inspeccion'
    _description = 'Inspección de mantenimiento'
    _rec_name = 'strReferencia'
    _order = 'id desc'
    _sql_constraints = [
        ('reference_unique', 'UNIQUE("strReferencia")', 'La referencia de la inspección ya existe.'),
    ]

    strReferencia = fields.Char(string='Referencia', required=True, readonly=True, copy=False)
    orden_trabajo_id = fields.Many2one(
        'upopark.orden_trabajo', string='Orden de trabajo',
        required=True, ondelete='restrict', index=True,
    )
    indisponibilidad_id = fields.Many2one(
        'upopark.indisponibilidad', string='Indisponibilidad documentada',
        ondelete='restrict', index=True,
    )
    inspector_id = fields.Many2one(
        'res.partner', string='Persona que realiza la inspección', ondelete='restrict',
    )
    dateFechaInspeccion = fields.Date(string='Fecha de inspección')
    resultado_id = fields.Many2one(
        'upopark.resultado', string='Resultado general',
        ondelete='restrict',
    )
    strObservaciones = fields.Text(string='Observaciones')
    elemento_inspeccionado_ids = fields.One2many(
        'upopark.elemento_inspeccionado', 'inspeccion_id',
        string='Puntos de comprobación', copy=False,
    )

    fPorcentajeConformidad = fields.Float(string='Porcentaje de conformidad', compute='_compute_porcentaje_conformidad', store=True, digits=(5, 2))

    @api.depends('elemento_inspeccionado_ids', 'elemento_inspeccionado_ids.selResultado')
    def _compute_porcentaje_conformidad(self):
        for rsInspeccion in self:
            rsPuntos = rsInspeccion.elemento_inspeccionado_ids
            iTotal = len(rsPuntos)
            iConformes = len(rsPuntos.filtered(lambda rsPunto: rsPunto.selResultado == 'passed'))
            rsInspeccion.fPorcentajeConformidad = 100.0 * iConformes / iTotal if iTotal else 0.0

    @api.onchange('orden_trabajo_id')
    def _onchange_orden_trabajo_id(self):
        if self.orden_trabajo_id and not self.inspector_id:
            self.inspector_id = self.orden_trabajo_id.responsable_id

    @api.model_create_multi
    def create(self, lstValores):
        return super().create([
            dict(dictValores, strReferencia=self.env['ir.sequence'].next_by_code('upopark.inspeccion'))
            for dictValores in lstValores
        ])

    @api.constrains('inspector_id', 'dateFechaInspeccion', 'resultado_id')
    def _comprobar_inspeccion_completada(self):
        for rsInspeccion in self:
            if rsInspeccion.resultado_id and not (rsInspeccion.inspector_id and rsInspeccion.dateFechaInspeccion):
                raise ValidationError('Indica quién realizó la inspección y en qué fecha antes de guardar su resultado.')

    iNumeroPuntos = fields.Integer(string='Puntos', compute='_compute_resumen_puntos', store=True)
    iPuntosPendientes = fields.Integer(string='Pendientes', compute='_compute_resumen_puntos', store=True)

    @api.depends('elemento_inspeccionado_ids', 'elemento_inspeccionado_ids.selResultado')
    def _compute_resumen_puntos(self):
        for record in self:
            record.iNumeroPuntos = len(record.elemento_inspeccionado_ids)
            record.iPuntosPendientes = len(record.elemento_inspeccionado_ids.filtered(lambda punto: punto.selResultado == 'pending'))

    @api.constrains('strObservaciones')
    def _check_strObservaciones_longitud(self):
        for record in self:
            if len(record.strObservaciones or "") > 4000:
                raise ValidationError('Observaciones: no puede superar 4000 caracteres.')

    @api.constrains('orden_trabajo_id')
    def _check_orden_trabajo_id_existente(self):
        for record in self:
            if not record.orden_trabajo_id or not record.orden_trabajo_id.exists():
                raise ValidationError('Orden: selecciona un registro existente.')

    @api.constrains('inspector_id')
    def _check_inspector_id_existente(self):
        for record in self:
            if record.inspector_id and not record.inspector_id.exists():
                raise ValidationError('Inspector: selecciona un registro existente.')

    @api.constrains('dateFechaInspeccion')
    def _check_fecha_futura(self):
        for record in self:
            if record.dateFechaInspeccion and record.dateFechaInspeccion > fields.Date.context_today(record):
                raise ValidationError('La fecha de una inspección realizada no puede ser futura.')

    @api.constrains('orden_trabajo_id', 'indisponibilidad_id')
    def _check_incidencia_coherente(self):
        for record in self:
            if record.orden_trabajo_id.incidencia_id and record.indisponibilidad_id.incidencia_id and record.orden_trabajo_id.incidencia_id != record.indisponibilidad_id.incidencia_id:
                raise ValidationError('La orden y la indisponibilidad deben corresponder a la misma incidencia.')

    @api.onchange('strObservaciones')
    def _onchange_normalizar_strObservaciones(self):
        for record in self:
            if record.strObservaciones:
                record.strObservaciones = record.strObservaciones.strip()

    def action_ver_puntos(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': 'Ver puntos',
                'res_model': 'upopark.elemento_inspeccionado', 'view_mode': 'list,form', 'views': [(False, 'list'), (False, 'form')], 'domain': [('inspeccion_id', '=', self.id)]}

    def action_imprimir_informe(self):
        self.ensure_one()
        self.check_access('read')
        if not self.env.user.has_group('upopark.group_mantenimiento_agent'):
            raise AccessError('El informe está reservado al equipo de mantenimiento.')
        return self.env.ref('upopark.action_upopark_mantenimiento_inspeccion_report').report_action(self)
