from odoo import models, fields, api
from odoo.exceptions import ValidationError

class TipoRecurso(models.Model):
    _name = 'upopark.tipo_recurso'
    _description = 'Tipo de Recurso'

    name = fields.Char(string='Código', required=True)
    nombre = fields.Char(string='Nombre', required=True)
    descripcion = fields.Text(string='Descripción')

    recurso_ids = fields.One2many('upopark.recurso', 'tipo_recurso_id', string='Recursos')

    total_recursos = fields.Integer(string='Total de recursos', compute='_compute_total_recursos', store=True)

    _sql_constraints = [
        ('codigo_unique', 'UNIQUE(name)', 'El código del tipo de recurso debe ser único.')
    ]

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.depends('recurso_ids')
    def _compute_total_recursos(self):
        for record in self:
            record.total_recursos = len(record.recurso_ids)

    @api.constrains('name')
    def _check_name_no_vacio(self):
        for record in self:
            if not (record.name or "").strip():
                raise ValidationError('El campo código no puede estar vacío.')

    @api.constrains('name')
    def _check_name_longitud(self):
        for record in self:
            if len(record.name or "") > 50:
                raise ValidationError('El campo código no puede superar 50 caracteres.')

    @api.constrains('nombre')
    def _check_nombre_no_vacio(self):
        for record in self:
            if not (record.nombre or "").strip():
                raise ValidationError('El campo nombre no puede estar vacío.')

    @api.constrains('nombre')
    def _check_nombre_longitud(self):
        for record in self:
            if len(record.nombre or "") > 100:
                raise ValidationError('El campo nombre no puede superar 100 caracteres.')

    @api.constrains('descripcion')
    def _check_longitud_descripcion(self):
        for record in self:
            if record.descripcion and not 5 <= len(record.descripcion.strip()) <= 250:
                raise ValidationError('La descripción debe tener entre 5 y 250 caracteres si se informa.')

    @api.model
    def cambiar_descripcion(self, registro_id, nuevo_valor):
        registro = self.browse(registro_id).exists()
        if not registro:
            raise ValidationError('El registro de tipo de recurso no existe.')
        registro.ensure_one()
        return registro.write({'descripcion': nuevo_valor})

    @api.ondelete(at_uninstall=False)
    def _unlink_if_en_uso(self):
        for record in self:
            if record.sudo().with_context(active_test=False).recurso_ids:
                raise ValidationError('No se puede eliminar el registro de tipo de recurso porque tiene registros asociados.')

    @api.model
    def obtener_sin_uso(self):
        return self.with_context(active_test=False).search_read(
            [('recurso_ids', '=', False)], ['name', 'total_recursos']
        )
