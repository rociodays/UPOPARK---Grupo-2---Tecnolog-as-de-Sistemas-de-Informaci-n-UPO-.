from odoo import models, fields, api
from odoo.exceptions import ValidationError

class EtiquetaAmbiental(models.Model):
    _name = 'upopark.etiqueta_ambiental'
    _description = 'Etiqueta Ambiental'

    name = fields.Char(string='Código DGT', required=True)
    descripcion = fields.Text(string='Descripción')
    color_distintivo = fields.Char(string='Color Distintivo', required=True)

    vehiculo_ids = fields.One2many('upopark.vehiculo', 'etiqueta_ambiental_id', string='Vehículos')

    total_vehiculos = fields.Integer(string='Total de vehículos', compute='_compute_total_vehiculos', store=True)

    _sql_constraints = [
        ('codigo_unique', 'UNIQUE(name)', 'El código de la etiqueta ambiental debe ser único.')
    ]

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.depends('vehiculo_ids')
    def _compute_total_vehiculos(self):
        for record in self:
            record.total_vehiculos = len(record.vehiculo_ids)

    @api.constrains('name')
    def _check_name_no_vacio(self):
        for record in self:
            if not (record.name or "").strip():
                raise ValidationError('El campo código DGT no puede estar vacío.')

    @api.constrains('name')
    def _check_name_longitud(self):
        for record in self:
            if len(record.name or "") > 30:
                raise ValidationError('El campo código DGT no puede superar 30 caracteres.')

    @api.constrains('color_distintivo')
    def _check_color_distintivo_no_vacio(self):
        for record in self:
            if not (record.color_distintivo or "").strip():
                raise ValidationError('El campo color distintivo no puede estar vacío.')

    @api.constrains('color_distintivo')
    def _check_color_distintivo_longitud(self):
        for record in self:
            if len(record.color_distintivo or "") > 50:
                raise ValidationError('El campo color distintivo no puede superar 50 caracteres.')

    @api.constrains('descripcion')
    def _check_longitud_descripcion(self):
        for record in self:
            if record.descripcion and not 5 <= len(record.descripcion.strip()) <= 250:
                raise ValidationError('La descripción debe tener entre 5 y 250 caracteres si se informa.')

    @api.model
    def cambiar_descripcion(self, registro_id, nuevo_valor):
        registro = self.browse(registro_id).exists()
        if not registro:
            raise ValidationError('El registro de etiqueta ambiental no existe.')
        registro.ensure_one()
        return registro.write({'descripcion': nuevo_valor})

    @api.ondelete(at_uninstall=False)
    def _unlink_if_en_uso(self):
        for record in self:
            if record.sudo().with_context(active_test=False).vehiculo_ids:
                raise ValidationError('No se puede eliminar el registro de etiqueta ambiental porque tiene registros asociados.')

    @api.model
    def obtener_sin_uso(self):
        return self.with_context(active_test=False).search_read(
            [('vehiculo_ids', '=', False)], ['name', 'total_vehiculos']
        )
