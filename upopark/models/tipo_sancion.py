from odoo import fields, models


class TipoSancion(models.Model):
    _name = 'upopark.tipo_sancion'
    _description = 'Tipo de Sanción'
    _rec_name = 'nombre'

    _sql_constraints = [
        ('tipo_sancion_nombre_uniq', 'UNIQUE(nombre)',
         'Ya existe un tipo de sanción con ese nombre.'),
    ]

    nombre = fields.Char(string='Nombre', required=True)
    descripcion = fields.Text(string='Descripción')
    sancion_ids = fields.One2many(
        'upopark.sancion', 'tipo_sancion_id', string='Sanciones',
    )
