from odoo import api, fields, models
from odoo.exceptions import ValidationError


class PlazoPago(models.Model):
    _name = 'upopark.plazo_pago'
    _description = 'Plazo de Pago'
    _rec_name = 'categoria'

    _sql_constraints = [
        ('plazo_pago_categoria_uniq', 'UNIQUE(categoria)',
         'Ya existe un plazo de pago con esa categoría.'),
        ('plazo_pago_dias_check', 'CHECK(dias >= 0)',
         'Los días del plazo de pago no pueden ser negativos.'),
    ]

    categoria = fields.Char(string='Categoría', required=True)
    dias = fields.Integer(string='Días', required=True, default=0)

    @api.constrains('dias')
    def _check_dias(self):
        for record in self:
            if record.dias < 0:
                raise ValidationError('Los días del plazo de pago no pueden ser negativos.')
