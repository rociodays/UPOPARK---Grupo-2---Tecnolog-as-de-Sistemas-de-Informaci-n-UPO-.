from odoo import api, fields, models
from odoo.exceptions import ValidationError


class TipoDescuento(models.Model):
    _name = 'upopark.tipo_descuento'
    _description = 'Tipo de Descuento'
    _rec_name = 'nombre'

    _sql_constraints = [
        ('tipo_descuento_codigo_uniq', 'UNIQUE(codigo)',
         'Ya existe un tipo de descuento con ese código.'),
        ('tipo_descuento_porcentaje_check', 'CHECK(porcentaje >= 0 AND porcentaje <= 100)',
         'El porcentaje de descuento debe estar entre 0 y 100 %.'),
    ]

    codigo = fields.Char(string='Código', required=True)
    nombre = fields.Char(string='Nombre', required=True)
    porcentaje = fields.Float(string='Porcentaje', required=True, default=0.0)
    descuento_asignado_ids = fields.One2many(
        'upopark.descuento_asignado', 'tipo_descuento_id',
        string='Descuentos Asignados',
    )

    @api.constrains('porcentaje')
    def _check_porcentaje(self):
        for record in self:
            if not 0 <= record.porcentaje <= 100:
                raise ValidationError('El porcentaje de descuento debe estar entre 0 y 100 %.')
