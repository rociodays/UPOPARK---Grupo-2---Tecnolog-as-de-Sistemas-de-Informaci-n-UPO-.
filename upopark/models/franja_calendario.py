from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime

class FranjaCalendario(models.Model):
    _name = 'upopark.franja_calendario'
    _description = 'Franjas de Calendario'
    _rec_name = 'dia_semana'

    dia_semana = fields.Selection([
        ('lunes', 'Lunes'),
        ('martes', 'Martes'),
        ('miercoles', 'Miércoles'),
        ('jueves', 'Jueves'),
        ('viernes', 'Viernes'),
        ('sabado', 'Sábado'),
        ('domingo', 'Domingo')
    ], string='Día de la Semana', required=True)
    
    hora_desde = fields.Char(string='Hora Desde', required=True, help='Formato HH:MM')
    hora_hasta = fields.Char(string='Hora Hasta', required=True, help='Formato HH:MM')
    
    calendario_id = fields.Many2one('upopark.calendario', string='Calendario', required=True, ondelete='cascade')

    duracion_horas = fields.Float(string='Duración (horas)', compute='_compute_duracion', store=True)

    _sql_constraints = [
        ('franja_uniq', 'UNIQUE(calendario_id, dia_semana, hora_desde)', 'Ya existe una franja para este día y hora en este calendario.'),
    ]

    @api.depends('hora_desde', 'hora_hasta')
    def _compute_duracion(self):
        for record in self:
            try:
                fmt = '%H:%M'
                h1 = datetime.strptime(record.hora_desde, fmt)
                h2 = datetime.strptime(record.hora_hasta, fmt)
                record.duracion_horas = (h2 - h1).total_seconds() / 3600.0
            except Exception:
                record.duracion_horas = 0.0

    @api.onchange('hora_desde')
    def _onchange_hora_desde(self):
        if self.hora_desde and not self.hora_hasta:
            try:
                h = datetime.strptime(self.hora_desde, '%H:%M')
                self.hora_hasta = (h.replace(hour=(h.hour + 2) % 24)).strftime('%H:%M')
            except Exception:
                pass

    @api.constrains('hora_desde', 'hora_hasta')
    def _check_horas(self):
        for record in self:
            try:
                fmt = '%H:%M'
                h1 = datetime.strptime(record.hora_desde, fmt)
                h2 = datetime.strptime(record.hora_hasta, fmt)
                if h1 >= h2:
                    raise ValidationError('La hora de inicio debe ser anterior a la hora de fin.')
            except ValueError:
                raise ValidationError('El formato de las horas debe ser HH:MM (ejemplo: 08:30).')
