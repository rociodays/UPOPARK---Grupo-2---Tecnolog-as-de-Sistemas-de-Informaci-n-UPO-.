from odoo import models, fields, api

class TipoCombustible(models.Model):
    _name = 'upopark.tipo_combustible'
    _description = 'Tipo de Combustible'

    name = fields.Char(string='Código', required=True)
    nombre = fields.Char(string='Nombre', required=True)
    descripcion = fields.Text(string='Descripción')

    vehiculo_ids = fields.One2many('upopark.vehiculo', 'tipo_combustible_id', string='Vehículos')

    total_vehiculos = fields.Integer(string='Total de vehículos', compute='_compute_total_vehiculos', store=True)

    _sql_constraints = [
        ('codigo_unique', 'UNIQUE(name)', 'El código del tipo de combustible debe ser único.'),
        ('nombre_unique', 'UNIQUE(nombre)', 'El nombre del tipo de combustible debe ser único.')
    ]

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.depends('vehiculo_ids')
    def _compute_total_vehiculos(self):
        for record in self:
            record.total_vehiculos = len(record.vehiculo_ids)