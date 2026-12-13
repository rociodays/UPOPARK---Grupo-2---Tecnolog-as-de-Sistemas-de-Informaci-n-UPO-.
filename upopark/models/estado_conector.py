from odoo import models, fields, api
from odoo.exceptions import ValidationError

class EstadoConector(models.Model):
    _name = 'upopark.estado_conector'
    _description = 'Estado del Conector'

    name = fields.Char(string='Estado', required=True)
    descripcion = fields.Text(string='Descripción')

    conector_ids = fields.One2many('upopark.conector', 'estado_conector_id', string='Conectores')

    total_conectores = fields.Integer(string='Total de conectores', compute='_compute_total_conectores', store=True)

    _sql_constraints = [
        ('estado_unique', 'UNIQUE(name)', 'El estado del conector debe ser único.')
    ]

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.depends('conector_ids')
    def _compute_total_conectores(self):
        for record in self:
            record.total_conectores = len(record.conector_ids)

    @api.constrains('name')
    def _check_name_no_vacio(self):
        for record in self:
            if not (record.name or "").strip():
                raise ValidationError('El campo estado no puede estar vacío.')

    @api.constrains('name')
    def _check_name_longitud(self):
        for record in self:
            if len(record.name or "") > 80:
                raise ValidationError('El campo estado no puede superar 80 caracteres.')

    @api.constrains('name')
    def _check_name_sin_control(self):
        for record in self:
            if any(ord(c) < 32 or ord(c) == 127 for c in (record.name or "")):
                raise ValidationError('El campo estado no puede contener caracteres de control ni saltos de línea.')

    @api.constrains('descripcion')
    def _check_longitud_descripcion(self):
        for record in self:
            if record.descripcion and not 5 <= len(record.descripcion.strip()) <= 250:
                raise ValidationError('La descripción debe tener entre 5 y 250 caracteres si se informa.')

    @api.constrains('name', 'descripcion')
    def _check_descripcion_distinta(self):
        for record in self:
            if record.descripcion and record.descripcion.strip().casefold() == (record.name or "").strip().casefold():
                raise ValidationError('La descripción no puede ser idéntica al estado.')

    @api.model
    def cambiar_descripcion(self, registro_id, nuevo_valor):
        registro = self.browse(registro_id).exists()
        if not registro:
            raise ValidationError('El registro de estado del conector no existe.')
        registro.ensure_one()
        return registro.write({'descripcion': nuevo_valor})

    @api.ondelete(at_uninstall=False)
    def _unlink_if_en_uso(self):
        for record in self:
            if record.sudo().with_context(active_test=False).conector_ids:
                raise ValidationError('No se puede eliminar el registro de estado del conector porque tiene registros asociados.')

    @api.model
    def obtener_sin_uso(self):
        return self.with_context(active_test=False).search_read(
            [('conector_ids', '=', False)], ['name', 'total_conectores']
        )
