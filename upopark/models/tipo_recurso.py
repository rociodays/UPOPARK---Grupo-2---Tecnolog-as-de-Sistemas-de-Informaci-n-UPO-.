from odoo import models, fields, api

class TipoRecurso(models.Model):
    _name = 'upopark.tipo_recurso'
    _description = 'Tipo de Recurso'

    name = fields.Char(string='Código', required=True)
    nombre = fields.Char(string='Nombre', required=True)
    descripcion = fields.Text(string='Descripción')

    recurso_ids = fields.One2many('upopark.recurso', 'tipo_recurso_id', string='Recursos')

    total_recursos = fields.Integer(string='Total de recursos', compute='_compute_total_recursos', store=True)

    _sql_constraints = [
        ('codigo_unique', 'UNIQUE(name)', 'El código del tipo de recurso debe ser único.')
    ]

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.depends('recurso_ids')
    def _compute_total_recursos(self):
        for record in self:
            record.total_recursos = len(record.recurso_ids)