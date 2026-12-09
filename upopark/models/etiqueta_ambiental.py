from odoo import models, fields, api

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