from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re


class Usuario(models.Model):
    _name = 'upopark.usuario'
    _description = 'Usuario del Parking'

    name = fields.Char(string='Nombre Completo', required=True)
    dni = fields.Char(string='DNI', required=True)
    email = fields.Char(string='Correo Electrónico', required=True)

    organizacion_id = fields.Many2one('upopark.organizacion', string='Organización')
    permiso_ids = fields.One2many('upopark.permiso_acceso', 'usuario_id', string='Permisos')
    sesion_ids = fields.One2many('upopark.sesion_recarga', 'usuario_id', string='Sesiones de Recarga')
    alegacion_ids = fields.One2many('upopark.alegacion', 'usuario_id', string='Alegaciones')

    num_permisos = fields.Integer(string='Nº Permisos', compute='_compute_estadisticas_usuario', store=True)
    num_sesiones = fields.Integer(string='Nº Sesiones', compute='_compute_estadisticas_usuario', store=True)
    total_kw_consumidos = fields.Float(string='Total kW Consumidos', compute='_compute_estadisticas_usuario', store=True)

    _sql_constraints = [
        ('dni_uniq', 'UNIQUE(dni)', 'El DNI del usuario ya está registrado.'),
        ('email_uniq', 'UNIQUE(email)', 'El correo electrónico ya está registrado.'),
    ]

    @api.depends('permiso_ids', 'sesion_ids', 'sesion_ids.kw_consumidos')
    def _compute_estadisticas_usuario(self):
        for record in self:
            record.num_permisos = len(record.permiso_ids)
            record.num_sesiones = len(record.sesion_ids)
            record.total_kw_consumidos = sum(record.sesion_ids.mapped('kw_consumidos'))

    @api.onchange('dni')
    def _onchange_dni(self):
        if self.dni:
            self.dni = self.dni.strip().upper()

    @api.onchange('email')
    def _onchange_email(self):
        if self.email:
            self.email = self.email.strip().lower()

    @api.constrains('dni')
    def _check_formato_dni(self):
        for record in self:
            if record.dni and not re.match(r'^(\d{8}[A-Z]|[XYZ]\d{7}[A-Z])$', record.dni.strip().upper()):
                raise ValidationError('El DNI/NIE debe tener 8 dígitos y una letra mayúscula (o formato NIE válido).')

    @api.constrains('email')
    def _check_formato_email(self):
        for record in self:
            if record.email and not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', record.email.strip()):
                raise ValidationError('El formato del correo electrónico no es válido.')