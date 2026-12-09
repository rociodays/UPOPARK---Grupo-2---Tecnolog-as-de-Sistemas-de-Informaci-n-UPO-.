from odoo import models, fields, api

class EstadoConector(models.Model):
    _name = 'upopark.estado_conector'
    _description = 'Estado del Conector'

    name = fields.Char(string='Estado', required=True)
    descripcion = fields.Text(string='Descripción')

    conector_ids = fields.One2many('upopark.conector', 'estado_conector_id', string='Conectores')

    total_conectores = fields.Integer(string='Total de conectores', compute='_compute_total_conectores', store=True)

    _sql_constraints = [
        ('estado_unique', 'UNIQUE(name)', 'El estado del conector debe ser único.')
    ]

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.depends('conector_ids')
    def _compute_total_conectores(self):
        for record in self:
            record.total_conectores = len(record.conector_ids)