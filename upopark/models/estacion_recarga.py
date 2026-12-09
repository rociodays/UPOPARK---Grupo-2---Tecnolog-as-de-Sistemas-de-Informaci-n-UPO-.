from odoo import models, fields, api
from odoo.exceptions import ValidationError


class EstacionRecarga(models.Model):
    _name = 'upopark.estacion_recarga'
    _description = 'Estación de Recarga EV'

    name = fields.Char(string='Nombre/Código Estación', required=True)
    estado = fields.Selection(
        [('operativa', 'Operativa'), ('mantenimiento', 'En Mantenimiento')],
        string='Estado',
        required=True,
        default='operativa'
    )

    estado_estacion_id = fields.Many2one('upopark.estado_estacion_recarga', string='Estado de la Estación')

    conector_ids = fields.One2many('upopark.conector', 'estacion_id', string='Conectores')

    num_conectores = fields.Integer(string='Nº Conectores', compute='_compute_capacidad_estacion', store=True)
    potencia_total_kw = fields.Float(string='Potencia Total Instalada (kW)', compute='_compute_capacidad_estacion', store=True)

    _sql_constraints = [
        ('name_uniq', 'UNIQUE(name)', 'Ya existe una estación de recarga con ese código.'),
    ]

    @api.depends('conector_ids', 'conector_ids.potencia_kw')
    def _compute_capacidad_estacion(self):
        for record in self:
            record.num_conectores = len(record.conector_ids)
            record.potencia_total_kw = sum(record.conector_ids.mapped('potencia_kw'))

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.onchange('estado_estacion_id')
    def _onchange_estado_estacion_id(self):
        if self.estado_estacion_id and self.estado_estacion_id.name:
            if 'mantenimiento' in self.estado_estacion_id.name.lower():
                self.estado = 'mantenimiento'
            elif 'operativa' in self.estado_estacion_id.name.lower():
                self.estado = 'operativa'

    @api.constrains('name')
    def _check_codigo_estacion(self):
        for record in self:
            if record.name and len(record.name.strip()) < 3:
                raise ValidationError('El código de la estación de recarga debe tener al menos 3 caracteres.')

    @api.constrains('estado', 'conector_ids')
    def _check_operativa_con_potencia(self):
        for record in self:
            if record.estado == 'operativa' and record.conector_ids and record.potencia_total_kw <= 0:
                raise ValidationError('Una estación operativa con conectores debe tener potencia total mayor a 0 kW.')
