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
                    raise ValidationError('La zona horaria no es válida. Ejemplo: Europe/Madrid.')

    @api.constrains('codigo')
    def _check_codigo_longitud(self):
        for record in self:
            if record.codigo and len(record.codigo) < 3:
                raise ValidationError('El código del calendario debe tener al menos 3 caracteres.')

    @api.constrains('nombre')
    def _check_nombre_longitud(self):
        for record in self:
            if record.nombre and len(record.nombre) > 100:
                raise ValidationError('El nombre del calendario no puede superar los 100 caracteres.')

    @api.constrains('codigo')
    def _check_codigo_alfanumerico(self):
        for record in self:
            if record.codigo and not record.codigo.isalnum():
                raise ValidationError('El código solo debe contener letras y números.')

    @api.constrains('zona_horaria', 'franja_ids')
    def _check_zona_con_franjas(self):
        for record in self:
            if record.franja_ids and not record.zona_horaria:
                raise ValidationError('Debes indicar una zona horaria si hay franjas.')

    @api.model
    def cambiar_zona_horaria(self, calendario_id, nueva_zona):
        calendario = self.browse(calendario_id)
        if calendario.exists():
            calendario.write({'zona_horaria': nueva_zona})

    @api.model
    def eliminar_calendario_seguro(self, calendario_id):
        calendario = self.browse(calendario_id)
        if not calendario.exists():
            raise ValidationError('El calendario no existe.')
        if calendario.recurso_ids:
            raise ValidationError('No se puede eliminar: hay recursos asociados.')
        calendario.unlink()

    @api.model
    def obtener_total_franjas_global(self):
        return sum(self.search([]).mapped('num_franjas'))

    @api.model
    def cambiar_nombre_calendario(self, calendario_id, nuevo_nombre):
        calendario = self.browse(calendario_id)
        if calendario.exists():
            calendario.write({'nombre': nuevo_nombre})
