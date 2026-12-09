from odoo import models, fields, api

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