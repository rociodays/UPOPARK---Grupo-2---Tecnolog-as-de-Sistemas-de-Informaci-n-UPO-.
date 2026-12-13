from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Indisponibilidad(models.Model):
    _name = 'upopark.indisponibilidad'
    _description = 'Indisponibilidad de un recurso'
    _rec_name = 'strReferencia'
    _rec_names_search = ['strReferencia', 'strMotivo']
    _order = 'dtInicio desc, id desc'
    _sql_constraints = [
        ('reference_unique', 'UNIQUE("strReferencia")', 'La referencia de la indisponibilidad ya existe.'),
        ('intervalo_valido', 'CHECK("dtFin" IS NULL OR "dtFin" > "dtInicio")',
         'El fin de la indisponibilidad debe ser posterior al inicio.'),
    ]

    strReferencia = fields.Char(string='Referencia', required=True, readonly=True, copy=False)
    strMotivo = fields.Text(string='Motivo', required=True)
    recurso_id = fields.Many2one(
        'upopark.recurso', string='Recurso', required=True,
        ondelete='restrict', index=True,
    )
    incidencia_id = fields.Many2one(
        'upopark.incidencia', string='Incidencia',
        ondelete='restrict', index=True,
    )
    dtInicio = fields.Datetime(string='Inicio', required=True, default=fields.Datetime.now)
    dtFin = fields.Datetime(string='Fin')
    inspeccion_ids = fields.One2many(
        'upopark.inspeccion', 'indisponibilidad_id',
        string='Inspecciones que la documentan', copy=False,
    )

    @api.depends('strReferencia')
    def _compute_display_name(self):
        for rsIndisponibilidad in self:
            rsIndisponibilidad.display_name = rsIndisponibilidad.strReferencia or 'Nueva indisponibilidad'

    @api.onchange('incidencia_id')
    def _onchange_incidencia_id(self):
        if self.incidencia_id and not self.strMotivo:
            self.strMotivo = self.incidencia_id.strAsunto

    @api.model_create_multi
    def create(self, lstValores):
        return super().create([
            dict(dictValores, strReferencia=self.env['ir.sequence'].next_by_code('upopark.indisponibilidad'))
            for dictValores in lstValores
        ])

    @api.constrains('dtInicio', 'dtFin')
    def _comprobar_intervalo(self):
        for rsIndisponibilidad in self:
            if (rsIndisponibilidad.dtInicio and rsIndisponibilidad.dtFin
                    and rsIndisponibilidad.dtFin <= rsIndisponibilidad.dtInicio):
                raise ValidationError('El fin de la indisponibilidad debe ser posterior al inicio.')

    fDuracionHoras = fields.Float(string='Duración cerrada (h)', compute='_compute_duracion', store=True)
    bSinFin = fields.Boolean(string='Sin fecha de fin', compute='_compute_sin_fin', store=True)
    iNumeroInspecciones = fields.Integer(string='Inspecciones', compute='_compute_numero_inspecciones', store=True)

    @api.depends('dtInicio', 'dtFin')
    def _compute_duracion(self):
        for record in self:
            record.fDuracionHoras = (record.dtFin - record.dtInicio).total_seconds() / 3600 if record.dtInicio and record.dtFin else 0.0

    @api.depends('dtFin')
    def _compute_sin_fin(self):
        for record in self:
            record.bSinFin = not record.dtFin

    @api.depends('inspeccion_ids')
    def _compute_numero_inspecciones(self):
        for record in self:
            record.iNumeroInspecciones = len(record.inspeccion_ids)

    def action_cerrar_ahora(self):
        for record in self:
            if not record.dtFin:
                record.dtFin = fields.Datetime.now()

    @api.constrains('strMotivo')
    def _check_strMotivo_vacio(self):
        for record in self:
            if not (record.strMotivo or "").strip():
                raise ValidationError('Motivo: introduce un valor no vacío.')

    @api.constrains('strMotivo')
    def _check_strMotivo_longitud(self):
        for record in self:
            if len(record.strMotivo or "") > 4000:
                raise ValidationError('Motivo: no puede superar 4000 caracteres.')

    @api.constrains('recurso_id')
    def _check_recurso_id_existente(self):
        for record in self:
            if not record.recurso_id or not record.recurso_id.exists():
                raise ValidationError('Recurso: selecciona un registro existente.')

    @api.constrains('incidencia_id')
    def _check_incidencia_id_existente(self):
        for record in self:
            if record.incidencia_id and not record.incidencia_id.exists():
                raise ValidationError('Incidencia: selecciona un registro existente.')

    @api.onchange('strMotivo')
    def _onchange_normalizar_strMotivo(self):
        for record in self:
            if record.strMotivo:
                record.strMotivo = record.strMotivo.strip()

    def action_ver_inspecciones(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': 'Ver inspecciones',
                'res_model': 'upopark.inspeccion', 'view_mode': 'list,form', 'views': [(False, 'list'), (False, 'form')], 'domain': [('indisponibilidad_id', '=', self.id)]}
