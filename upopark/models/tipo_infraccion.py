from odoo import api, fields, models
from odoo.exceptions import ValidationError


class TipoInfraccion(models.Model):
    _name = 'upopark.tipo_infraccion'
    _description = 'Tipo de Infracción'
    _rec_name = 'gravedad'

    _sql_constraints = [
        ('tipo_infraccion_gravedad_uniq', 'UNIQUE(gravedad)',
         'Ya existe un tipo de infracción con esa gravedad.'),
        ('tipo_infraccion_importe_check', 'CHECK(importe_sugerido >= 0)',
         'El importe sugerido no puede ser negativo.'),
    ]

    gravedad = fields.Char(string='Gravedad', required=True)
    importe_sugerido = fields.Float(string='Importe Sugerido', required=True, default=0.0)

    @api.constrains('importe_sugerido')
    def _check_importe(self):
        for record in self:
            if record.importe_sugerido < 0:
                raise ValidationError('El importe sugerido no puede ser negativo.')
