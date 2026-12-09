from odoo import models, fields, api

class TipoConector(models.Model):
    _name = 'upopark.tipo_conector'
    _description = 'Tipo de Conector'

    name = fields.Char(string='Tipo', required=True)
    nombre = fields.Char(string='Nombre', required=True)
    corriente = fields.Selection([
        ('ca', 'Corriente Alterna'),
        ('cc', 'Corriente Continua')
    ], string='Corriente', required=True)

    conector_ids = fields.One2many('upopark.conector', 'tipo_conector_id', string='Conectores')

    total_conectores = fields.Integer(string='Total de conectores', compute='_compute_total_conectores', store=True)

    _sql_constraints = [
        ('tipo_unique', 'UNIQUE(name)', 'El tipo de conector debe ser único.')
    ]

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.depends('conector_ids')
    def _compute_total_conectores(self):
        for record in self:
            record.total_conectores = len(record.conector_ids)