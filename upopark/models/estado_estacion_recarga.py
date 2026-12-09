from odoo import models, fields, api

class EstadoEstacionRecarga(models.Model):
    _name = 'upopark.estado_estacion_recarga'
    _description = 'Estado Estación de Recarga'

    name = fields.Char(string='Estado', required=True)
    descripcion = fields.Text(string='Descripción')

    estacion_ids = fields.One2many('upopark.estacion_recarga', 'estado_estacion_id', string='Estaciones de Recarga')

    total_estaciones = fields.Integer(string='Total de estaciones', compute='_compute_total_estaciones', store=True)

    _sql_constraints = [
        ('estado_unique', 'UNIQUE(name)', 'El estado de la estación de recarga debe ser único.')
    ]

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.depends('estacion_ids')
    def _compute_total_estaciones(self):
        for record in self:
            record.total_estaciones = len(record.estacion_ids)