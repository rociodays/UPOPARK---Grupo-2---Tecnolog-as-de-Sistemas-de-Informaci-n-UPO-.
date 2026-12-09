from odoo import models, fields, api

class EstadoEstancia(models.Model):
    _name = 'upopark.estado_estancia'
    _description = 'Estado de la Estancia'

    name = fields.Char(string='Estado', required=True)
    descripcion = fields.Text(string='Descripción')

    estancia_ids = fields.One2many('upopark.estancia', 'estado_estancia_id', string='Estancias')

    total_estancias = fields.Integer(string='Total de estancias', compute='_compute_total_estancias', store=True)

    _sql_constraints = [
        ('estado_unique', 'UNIQUE(name)', 'El estado de la estancia debe ser único.')
    ]

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.depends('estancia_ids')
    def _compute_total_estancias(self):
        for record in self:
            record.total_estancias = len(record.estancia_ids)