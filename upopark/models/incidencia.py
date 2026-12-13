from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Incidencia(models.Model):
    _name = 'upopark.incidencia'
    _description = 'Incidencia'
    _rec_name = 'strReferencia'
    _rec_names_search = ['strReferencia', 'strAsunto']
    _order = 'id desc'
    _sql_constraints = [
        ('reference_unique', 'UNIQUE("strReferencia")', 'La referencia de incidencia ya existe.'),
    ]

    strReferencia = fields.Char(string='Referencia', required=True, readonly=True, copy=False)
    strAsunto = fields.Char(string='Asunto', required=True)
    strDescripcion = fields.Text(string='Descripción')
    tipo_incidencia_id = fields.Many2one(
        'upopark.tipo_incidencia', string='Tipo',
        required=True, ondelete='restrict', index=True,
    )
    estado_incidencia_id = fields.Many2one(
        'upopark.estado_incidencia', string='Estado',
        required=True, ondelete='restrict', index=True,
    )
    contacto_reporta_id = fields.Many2one(
        'res.partner', string='Contacto que reporta', required=True, ondelete='restrict',
    )
    orden_trabajo_ids = fields.One2many(
        'upopark.orden_trabajo', 'incidencia_id', string='Órdenes de trabajo',
    )
    indisponibilidad_ids = fields.One2many(
        'upopark.indisponibilidad', 'incidencia_id',
        string='Indisponibilidades', copy=False,
    )

    @api.depends('strReferencia', 'strAsunto')
    def _compute_display_name(self):
        for rsIncidencia in self:
            lstPartes = [
                strParte for strParte in (rsIncidencia.strReferencia, rsIncidencia.strAsunto)
                if strParte
            ]
            rsIncidencia.display_name = ' · '.join(lstPartes) or 'Nueva incidencia'

    @api.model_create_multi
    def create(self, lstValores):
        return super().create([
            dict(dictValores, strReferencia=self.env['ir.sequence'].next_by_code('upopark.incidencia'))
            for dictValores in lstValores
        ])

    iNumeroOrdenes = fields.Integer(string='Órdenes', compute='_compute_resumen', store=True)
    iNumeroIndisponibilidades = fields.Integer(string='Número de indisponibilidades', compute='_compute_resumen', store=True)

    @api.depends('orden_trabajo_ids', 'indisponibilidad_ids')
    def _compute_resumen(self):
        for record in self:
            record.iNumeroOrdenes = len(record.orden_trabajo_ids)
            record.iNumeroIndisponibilidades = len(record.indisponibilidad_ids)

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

    @api.constrains('strDescripcion')
    def _check_strDescripcion_longitud(self):
        for record in self:
            if len(record.strDescripcion or "") > 4000:
                raise ValidationError('Descripción: no puede superar 4000 caracteres.')

    @api.constrains('tipo_incidencia_id')
    def _check_tipo_incidencia_id_existente(self):
        for record in self:
            if not record.tipo_incidencia_id or not record.tipo_incidencia_id.exists():
                raise ValidationError('Tipo: selecciona un registro existente.')

    @api.constrains('estado_incidencia_id')
    def _check_estado_incidencia_id_existente(self):
        for record in self:
            if not record.estado_incidencia_id or not record.estado_incidencia_id.exists():
                raise ValidationError('Estado: selecciona un registro existente.')

    @api.constrains('contacto_reporta_id')
    def _check_contacto_reporta_id_existente(self):
        for record in self:
            if not record.contacto_reporta_id or not record.contacto_reporta_id.exists():
                raise ValidationError('Contacto: selecciona un registro existente.')

    @api.onchange('strAsunto')
    def _onchange_normalizar_strAsunto(self):
        for record in self:
            if record.strAsunto:
                record.strAsunto = record.strAsunto.strip()

    def action_ver_ordenes(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': 'Ver ordenes',
                'res_model': 'upopark.orden_trabajo', 'view_mode': 'list,form', 'views': [(False, 'list'), (False, 'form')], 'domain': [('incidencia_id', '=', self.id)]}

    def action_ver_indisponibilidades(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': 'Ver indisponibilidades',
                'res_model': 'upopark.indisponibilidad', 'view_mode': 'list,form', 'views': [(False, 'list'), (False, 'form')], 'domain': [('incidencia_id', '=', self.id)]}
