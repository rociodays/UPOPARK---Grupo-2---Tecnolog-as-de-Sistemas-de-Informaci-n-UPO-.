from odoo import models, fields, api
from odoo.exceptions import ValidationError

class MarcaVehiculo(models.Model):
    _name = 'upopark.marca_vehiculo'
    _description = 'Marca de Vehículo'

    name = fields.Char(string='Nombre de la Marca', required=True)
    codigo = fields.Char(string='Código', required=True)
    pais_origen = fields.Char(string='País de Origen')

    vehiculo_ids = fields.One2many('upopark.vehiculo', 'marca_vehiculo_id', string='Vehículos')

    total_vehiculos = fields.Integer(string='Total de vehículos', compute='_compute_total_vehiculos', store=True)

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE(name)', 'El nombre de la marca debe ser único.')
    ]

    @api.onchange('codigo')
    def _onchange_codigo(self):
        if self.codigo:
            self.codigo = self.codigo.strip().upper()

    @api.depends('vehiculo_ids')
    def _compute_total_vehiculos(self):
        for record in self:
            record.total_vehiculos = len(record.vehiculo_ids)

    @api.constrains('name')
    def _check_name_no_vacio(self):
        for record in self:
            if not (record.name or "").strip():
                raise ValidationError('El campo nombre de la marca no puede estar vacío.')

    @api.constrains('name')
    def _check_name_longitud(self):
        for record in self:
            if len(record.name or "") > 100:
                raise ValidationError('El campo nombre de la marca no puede superar 100 caracteres.')

    @api.constrains('codigo')
    def _check_codigo_no_vacio(self):
        for record in self:
            if not (record.codigo or "").strip():
                raise ValidationError('El campo código no puede estar vacío.')

    @api.constrains('codigo')
    def _check_formato_codigo(self):
        for record in self:
            if len(record.codigo or "") > 20 or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in (record.codigo or "")):
                raise ValidationError('El código de marca debe tener como máximo 20 caracteres y no contener espacios ni caracteres de control.')

    @api.constrains('pais_origen')
    def _check_pais_origen_longitud(self):
        for record in self:
            if record.pais_origen and (not record.pais_origen.strip() or len(record.pais_origen.strip()) > 100):
                raise ValidationError('El campo país de origen, si se informa, debe tener entre 1 y 100 caracteres.')

    @api.model
    def actualizar_pais_origen(self, registro_id, nuevo_valor):
        registro = self.browse(registro_id).exists()
        if not registro:
            raise ValidationError('El registro de marca de vehículo no existe.')
        registro.ensure_one()
        return registro.write({'pais_origen': nuevo_valor})

    @api.ondelete(at_uninstall=False)
    def _unlink_if_en_uso(self):
        for record in self:
            if record.sudo().with_context(active_test=False).vehiculo_ids:
                raise ValidationError('No se puede eliminar el registro de marca de vehículo porque tiene registros asociados.')

    @api.model
    def obtener_sin_uso(self):
        return self.with_context(active_test=False).search_read(
            [('vehiculo_ids', '=', False)], ['name', 'total_vehiculos']
        )
