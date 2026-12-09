from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class EventoCampus(models.Model):
    _name = 'upopark.evento_campus'
    _description = 'Evento Campus'
    _rec_name = 'nombre'

    nombre = fields.Char(string='Nombre', required=True)
    fecha_inicio = fields.Datetime(string='Fecha Inicio', required=True)
    fecha_fin = fields.Datetime(string='Fecha Fin', required=True)
    calendario_id = fields.Many2one(
        'upopark.calendario', string='Calendario', required=True,
        ondelete='restrict', index=True,
    )
    duracion_horas = fields.Float(
        string='Duración (horas)', compute='_compute_duracion_horas',
        readonly=True, store=True,
    )

    @api.onchange('fecha_inicio')
    def _onchange_fecha_inicio(self):
        # Propuesta de 2 horas; el usuario puede ajustar fecha_fin después.
        for record in self:
            if record.fecha_inicio and (not record.fecha_fin or record.fecha_fin <= record.fecha_inicio):
                record.fecha_fin = record.fecha_inicio + timedelta(hours=2)

    @api.depends('fecha_inicio', 'fecha_fin')
    def _compute_duracion_horas(self):
        for record in self:
            if record.fecha_inicio and record.fecha_fin:
                record.duracion_horas = (record.fecha_fin - record.fecha_inicio).total_seconds() / 3600.0
            else:
                record.duracion_horas = 0.0

    @api.constrains('fecha_inicio', 'fecha_fin')
    def _check_fechas(self):
        for record in self:
            if record.fecha_inicio and record.fecha_fin and record.fecha_fin <= record.fecha_inicio:
                raise ValidationError('La fecha de fin debe ser posterior a la fecha de inicio del evento.')
