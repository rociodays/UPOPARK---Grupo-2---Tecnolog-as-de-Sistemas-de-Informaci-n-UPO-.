from odoo import models, fields, api
from odoo.exceptions import ValidationError

class TipoConector(models.Model):
    _name = 'upopark.tipo_conector'
    _description = 'Tipo de Conector'

    name = fields.Char(string='Tipo', required=True)
    nombre = fields.Char(string='Nombre', required=True)
    corriente = fields.Selection([
        ('ca', 'Corriente Alterna'),
        ('cc', 'Corriente Continua')
    ], string='Corriente', required=True)

    conector_ids = fields.One2many('upopark.conector', 'tipo_conector_id', string='Conectores')

    total_conectores = fields.Integer(string='Total de conectores', compute='_compute_total_conectores', store=True)

    _sql_constraints = [
        ('tipo_unique', 'UNIQUE(name)', 'El tipo de conector debe ser único.')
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
                raise ValidationError('El campo código no puede estar vacío.')

    @api.constrains('name')
    def _check_name_longitud(self):
        for record in self:
            if len(record.name or "") > 50:
                raise ValidationError('El campo código no puede superar 50 caracteres.')

    @api.constrains('name')
    def _check_name_sin_control(self):
        for record in self:
            if any(ord(c) < 32 or ord(c) == 127 for c in (record.name or "")):
                raise ValidationError('El campo código no puede contener caracteres de control ni saltos de línea.')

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

    @api.model
    def actualizar_nombre(self, registro_id, nuevo_valor):
        registro = self.browse(registro_id).exists()
        if not registro:
            raise ValidationError('El registro de tipo de conector no existe.')
        registro.ensure_one()
        return registro.write({'nombre': nuevo_valor})

    @api.ondelete(at_uninstall=False)
    def _unlink_if_en_uso(self):
        for record in self:
            if record.sudo().with_context(active_test=False).conector_ids:
                raise ValidationError('No se puede eliminar el registro de tipo de conector porque tiene registros asociados.')

    @api.model
    def obtener_sin_uso(self):
        return self.with_context(active_test=False).search_read(
            [('conector_ids', '=', False)], ['name', 'total_conectores']
        )
