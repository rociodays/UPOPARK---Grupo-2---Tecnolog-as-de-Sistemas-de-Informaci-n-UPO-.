from odoo import api, fields, models
from odoo.exceptions import ValidationError


class MetodoPago(models.Model):
    _name = 'upopark.metodo_pago'
    _description = 'Método de Pago'
    _rec_name = 'metodo'

    _sql_constraints = [
        ('metodo_pago_metodo_uniq', 'UNIQUE(metodo)',
         'Ya existe un método de pago con ese nombre.'),
        ('metodo_pago_comision_check', 'CHECK(comision >= 0 AND comision <= 100)',
         'La comisión debe estar entre 0 y 100 %.'),
    ]

    metodo = fields.Char(string='Método', required=True)
    comision = fields.Float(string='Comisión', required=True, default=0.0)
    descripcion = fields.Text(string='Descripción')
    entidad_bancaria_ids = fields.Many2many(
        'upopark.entidad_bancaria', 'upopark_entidad_metodo_rel',
        'metodo_id', 'entidad_id', string='Entidades Bancarias',
    )

    @api.onchange('comision')
    def _onchange_comision(self):
        for record in self:
            if record.comision < 0 or record.comision > 100:
                return {'warning': {
                    'title': 'Comisión no válida',
                    'message': 'La comisión debe estar entre 0 y 100 %.',
                }}

    @api.constrains('comision')
    def _check_comision(self):
        for record in self:
            if not 0 <= record.comision <= 100:
                raise ValidationError('La comisión debe estar entre 0 y 100 %.')
