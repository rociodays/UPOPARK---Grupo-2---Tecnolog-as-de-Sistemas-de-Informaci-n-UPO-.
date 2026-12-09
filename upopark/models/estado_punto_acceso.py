from odoo import models, fields, api

class EstadoPuntoAcceso(models.Model):
    _name = 'upopark.estado_punto_acceso'
    _description = 'Estado Punto de Acceso'

    name = fields.Char(string='Estado', required=True)
    descripcion = fields.Text(string='Descripción')

    punto_acceso_ids = fields.One2many('upopark.punto_acceso', 'estado_punto_acceso_id', string='Puntos de Acceso')

    total_puntos_acceso = fields.Integer(string='Total de puntos de acceso', compute='_compute_total_puntos_acceso', store=True)

    _sql_constraints = [
        ('estado_unique', 'UNIQUE(name)', 'El estado del punto de acceso debe ser único.')
    ]

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.depends('punto_acceso_ids')
    def _compute_total_puntos_acceso(self):
        for record in self:
            record.total_puntos_acceso = len(record.punto_acceso_ids)