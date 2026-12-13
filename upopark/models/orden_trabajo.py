from odoo import api, fields, models
from odoo.exceptions import ValidationError


class OrdenTrabajo(models.Model):
    _name = 'upopark.orden_trabajo'
    _description = 'Orden de trabajo'
    _rec_name = 'strReferencia'
    _order = 'dtInicioPrevisto desc, id desc'
    _sql_constraints = [
        ('reference_unique', 'UNIQUE("strReferencia")', 'La referencia de la orden ya existe.'),
    ]

    strReferencia = fields.Char(string='Referencia', required=True, readonly=True, copy=False)
    strAsunto = fields.Char(string='Asunto', required=True)
    dtInicioPrevisto = fields.Datetime(string='Inicio previsto')
    incidencia_id = fields.Many2one(
        'upopark.incidencia', string='Incidencia', ondelete='restrict', index=True,
    )
    responsable_id = fields.Many2one(
        'res.partner', string='Responsable', required=True, ondelete='restrict',
    )
    tarea_ids = fields.One2many(
        'upopark.tarea', 'orden_trabajo_id', string='Tareas', copy=False,
    )
    inspeccion_ids = fields.One2many(
        'upopark.inspeccion', 'orden_trabajo_id', string='Inspecciones', copy=False,
    )

    iNumeroTareas = fields.Integer(string='Número de tareas', compute='_compute_numero_tareas', store=True)

    @api.depends('tarea_ids')
    def _compute_numero_tareas(self):
        for rsOrden in self:
            rsOrden.iNumeroTareas = len(rsOrden.tarea_ids)

    @api.onchange('incidencia_id')
    def _onchange_incidencia_id(self):
        if self.incidencia_id and not self.strAsunto:
            self.strAsunto = self.incidencia_id.strAsunto

    @api.model_create_multi
    def create(self, lstValores):
        return super().create([
            dict(dictValores, strReferencia=self.env['ir.sequence'].next_by_code('upopark.orden_trabajo'))
            for dictValores in lstValores
        ])

    colaborador_ids = fields.Many2many('res.partner', 'upopark_orden_colaborador_rel', 'orden_id', 'partner_id', string='Colaboradores')
    iNumeroInspecciones = fields.Integer(string='Número de inspecciones', compute='_compute_numero_inspecciones', store=True)
    iTareasCompletadas = fields.Integer(string='Tareas completadas', compute='_compute_tareas_completadas', store=True)

    @api.depends('inspeccion_ids')
    def _compute_numero_inspecciones(self):
        for record in self:
            record.iNumeroInspecciones = len(record.inspeccion_ids)

    @api.depends('tarea_ids', 'tarea_ids.bCompletada')
    def _compute_tareas_completadas(self):
        for record in self:
            record.iTareasCompletadas = len(record.tarea_ids.filtered('bCompletada'))

    @api.constrains('strAsunto')
    def _check_strAsunto_vacio(self):
        for record in self:
            if not (record.strAsunto or "").strip():
                raise ValidationError('Asunto: introduce un valor no vacío.')

    @api.constrains('strAsunto')
    def _check_strAsunto_longitud(self):
        for record in self:
            if len(record.strAsunto or "") > 200:
                raise ValidationError('Asunto: no puede superar 200 caracteres.')

    @api.constrains('responsable_id')
    def _check_responsable_id_existente(self):
        for record in self:
            if not record.responsable_id or not record.responsable_id.exists():
                raise ValidationError('Responsable: selecciona un registro existente.')

    @api.constrains('incidencia_id')
    def _check_incidencia_id_existente(self):
        for record in self:
            if record.incidencia_id and not record.incidencia_id.exists():
                raise ValidationError('Incidencia: selecciona un registro existente.')

    @api.constrains('responsable_id', 'colaborador_ids')
    def _check_colaboradores(self):
        for record in self:
            if record.responsable_id and record.responsable_id in record.colaborador_ids:
                raise ValidationError('El responsable no debe repetirse como colaborador.')

    @api.onchange('strAsunto')
    def _onchange_normalizar_strAsunto(self):
        for record in self:
            if record.strAsunto:
                record.strAsunto = record.strAsunto.strip()

    def action_ver_tareas(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': 'Ver tareas',
                'res_model': 'upopark.tarea', 'view_mode': 'list,form', 'views': [(False, 'list'), (False, 'form')], 'domain': [('orden_trabajo_id', '=', self.id)]}

    def action_ver_inspecciones(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': 'Ver inspecciones',
                'res_model': 'upopark.inspeccion', 'view_mode': 'list,form', 'views': [(False, 'list'), (False, 'form')], 'domain': [('orden_trabajo_id', '=', self.id)]}
