from odoo import models, fields, api

class TipoServicioCargo(models.Model):
    _name = 'upopark.tipo_servicio_cargo'
    _description = 'Tipo de servicio de Cargo'
    _rec_name = 'tipo'

    tipo = fields.Char(string='Tipo', required=True)
    descripcion = fields.Char(string='Descripcion')

    cargo_ids = fields.One2many('upopark.cargo', 'tipo_servicio_cargo_id', string='Cargos')

    _sql_constraints = [('tipo_uniq', 'unique(tipo)', 'El tipo de servicio debe ser único.')]