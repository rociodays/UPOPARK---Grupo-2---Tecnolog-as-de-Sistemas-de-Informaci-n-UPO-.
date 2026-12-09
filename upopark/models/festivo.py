from odoo import fields, models


class Festivo(models.Model):
    _name = 'upopark.festivo'
    _description = 'Festivo'
    _rec_name = 'nombre'

    # Un calendario no puede tener dos festivos en la misma fecha.
    _sql_constraints = [
        ('festivo_calendario_fecha_uniq', 'UNIQUE(calendario_id, fecha)',
         'Ya existe un festivo en esa fecha para el calendario indicado.'),
    ]

    nombre = fields.Char(string='Nombre', required=True)
    fecha = fields.Date(string='Fecha', required=True)
    calendario_id = fields.Many2one(
        'upopark.calendario', string='Calendario', required=True,
        ondelete='restrict', index=True,
    )
