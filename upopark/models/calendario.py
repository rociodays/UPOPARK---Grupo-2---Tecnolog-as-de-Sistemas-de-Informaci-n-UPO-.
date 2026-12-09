from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Calendario(models.Model):
    _name = 'upopark.calendario'
    _description = 'Calendario Base'
    _rec_name = 'nombre'

    codigo = fields.Char(string='Código', required=True)
    nombre = fields.Char(string='Nombre', required=True)
    zona_horaria = fields.Char(string='Zona Horaria', default='Europe/Madrid')
    activo = fields.Boolean(string='Activo', default=True)
    organizacion_id = fields.Many2one('upopark.organizacion', string='Organización', ondelete='set null')

    franja_ids = fields.One2many('upopark.franja_calendario', 'calendario_id', string='Franjas Horarias')
    recurso_ids = fields.One2many('upopark.recurso', 'calendario_id', string='Recursos')
    evento_ids = fields.One2many('upopark.evento_campus', 'calendario_id', string='Eventos')
    festivo_ids = fields.One2many('upopark.festivo', 'calendario_id', string='Festivos')

    num_franjas = fields.Integer(string='Nº de Franjas', compute='_compute_num_franjas', store=True)

    _sql_constraints = [
        ('codigo_uniq', 'UNIQUE(codigo)', 'El código del calendario ya está registrado.'),
    ]

    @api.depends('franja_ids')
    def _compute_num_franjas(self):
        for record in self:
            record.num_franjas = len(record.franja_ids)

    @api.onchange('codigo')
    def _onchange_codigo(self):
        if self.codigo:
            self.codigo = self.codigo.upper().strip()

    @api.constrains('zona_horaria')
    def _check_zona_horaria(self):
        import zoneinfo
        for record in self:
            if record.zona_horaria:
                try:
                    zoneinfo.ZoneInfo(record.zona_horaria)
                except Exception:
                    raise ValidationError('La zona horaria no es válida. Ejemplo correcto: Europe/Madrid.')
