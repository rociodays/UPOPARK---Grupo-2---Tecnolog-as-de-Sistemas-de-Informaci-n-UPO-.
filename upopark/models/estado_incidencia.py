from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EstadoIncidencia(models.Model):
    _name = 'upopark.estado_incidencia'
    _description = 'Estado de incidencia'
    _rec_name = 'strNombre'
    _order = 'strNombre, id'
    _sql_constraints = [
        ('name_unique', 'UNIQUE("strNombre")', 'Ya existe una entrada con ese nombre.'),
    ]

    strNombre = fields.Char(string='Nombre', required=True)
    strDescripcion = fields.Text(string='Descripción')

    registro_ids = fields.One2many('upopark.incidencia', 'estado_incidencia_id', string='Registros asociados')
    iNumeroRegistros = fields.Integer(string='Número de registros asociados', compute='_compute_registros', store=True)
    bEnUso = fields.Boolean(string='En uso', compute='_compute_en_uso', store=True)

    @api.depends('registro_ids')
    def _compute_registros(self):
        for record in self:
            record.iNumeroRegistros = len(record.registro_ids)

    @api.depends('iNumeroRegistros')
    def _compute_en_uso(self):
        for record in self:
            record.bEnUso = bool(record.iNumeroRegistros)

    @api.constrains('strNombre')
    def _check_strNombre_vacio(self):
        for record in self:
            if not (record.strNombre or "").strip():
                raise ValidationError('Nombre: introduce un valor no vacío.')

    @api.constrains('strNombre')
    def _check_strNombre_longitud(self):
        for record in self:
            if len(record.strNombre or "") > 100:
                raise ValidationError('Nombre: no puede superar 100 caracteres.')

    @api.constrains('strDescripcion')
    def _check_strDescripcion_longitud(self):
        for record in self:
            if len(record.strDescripcion or "") > 1000:
                raise ValidationError('Descripción: no puede superar 1000 caracteres.')

    @api.constrains('strNombre', 'strDescripcion')
    def _check_descripcion_distinta(self):
        for record in self:
            if record.strDescripcion and record.strDescripcion.strip().casefold() == (record.strNombre or "").strip().casefold():
                raise ValidationError('La descripción debe aportar información distinta del nombre.')

    @api.constrains('strNombre')
    def _check_nombre_normalizado(self):
        for record in self:
            if record.strNombre and record.strNombre != record.strNombre.strip():
                raise ValidationError('El nombre no debe tener espacios al principio o al final.')

    @api.onchange('strNombre')
    def _onchange_normalizar_strNombre(self):
        for record in self:
            if record.strNombre:
                record.strNombre = record.strNombre.strip()

    @api.onchange('strDescripcion')
    def _onchange_normalizar_strDescripcion(self):
        for record in self:
            if record.strDescripcion:
                record.strDescripcion = record.strDescripcion.strip()

    def action_ver_registros(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': 'Ver registros',
                'res_model': 'upopark.incidencia', 'view_mode': 'list,form', 'views': [(False, 'list'), (False, 'form')], 'domain': [('estado_incidencia_id', '=', self.id)]}
