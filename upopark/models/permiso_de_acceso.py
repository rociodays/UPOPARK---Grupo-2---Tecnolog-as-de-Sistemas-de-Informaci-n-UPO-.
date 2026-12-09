from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import timedelta


class PermisoAcceso(models.Model):
    _name = 'upopark.permiso_acceso'
    _description = 'Permiso de Acceso'

    name = fields.Char(string='Código de Permiso', required=True)
    fecha_inicio = fields.Datetime(string='Válido desde', required=True, default=fields.Datetime.now)
    fecha_fin = fields.Datetime(string='Válido hasta', required=True)

    usuario_id = fields.Many2one('upopark.usuario', string='Usuario Autorizado', required=True)
    punto_acceso_id = fields.Many2one('upopark.punto_acceso', string='Punto de Acceso', required=True)

    duracion_horas = fields.Float(string='Duración (Horas)', compute='_compute_duracion_horas', store=True)
    vigente = fields.Boolean(string='Vigente Actualmente', compute='_compute_vigente', store=False)

    _sql_constraints = [
        ('name_uniq', 'UNIQUE(name)', 'El código de permiso ya está registrado.'),
        ('fechas_validas_check', 'CHECK(fecha_fin > fecha_inicio)', 'La fecha de fin del permiso debe ser posterior a la de inicio.'),
    ]

    @api.depends('fecha_inicio', 'fecha_fin')
    def _compute_duracion_horas(self):
        for record in self:
            if record.fecha_inicio and record.fecha_fin and record.fecha_fin > record.fecha_inicio:
                diferencia = record.fecha_fin - record.fecha_inicio
                record.duracion_horas = diferencia.total_seconds() / 3600.0
            else:
                record.duracion_horas = 0.0

    @api.depends('fecha_inicio', 'fecha_fin')
    def _compute_vigente(self):
        ahora = fields.Datetime.now()
        for record in self:
            record.vigente = bool(
                record.fecha_inicio and record.fecha_fin
                and record.fecha_inicio <= ahora <= record.fecha_fin
            )

    @api.onchange('fecha_inicio')
    def _onchange_fecha_inicio(self):
        if self.fecha_inicio and (not self.fecha_fin or self.fecha_fin <= self.fecha_inicio):
            self.fecha_fin = self.fecha_inicio + timedelta(days=30)

    @api.onchange('usuario_id', 'punto_acceso_id')
    def _onchange_generar_codigo(self):
        if self.usuario_id and self.punto_acceso_id and not self.name:
            self.name = f"PERM-{self.usuario_id.dni}-{self.punto_acceso_id.name}"

    @api.constrains('fecha_inicio', 'fecha_fin')
    def _check_fechas_permiso(self):
        for record in self:
            if record.fecha_inicio and record.fecha_fin and record.fecha_fin <= record.fecha_inicio:
                raise ValidationError('La fecha de fin del permiso debe ser posterior a la fecha de inicio.')

    @api.constrains('usuario_id', 'punto_acceso_id', 'fecha_inicio', 'fecha_fin')
    def _check_solapamiento_permiso(self):
        for record in self:
            if record.usuario_id and record.punto_acceso_id and record.fecha_inicio and record.fecha_fin:
                solapados = self.search([
                    ('id', '!=', record.id),
                    ('usuario_id', '=', record.usuario_id.id),
                    ('punto_acceso_id', '=', record.punto_acceso_id.id),
                    ('fecha_inicio', '<', record.fecha_fin),
                    ('fecha_fin', '>', record.fecha_inicio),
                ])
                if solapados:
                    raise ValidationError('El usuario ya tiene un permiso activo que se solapa en ese punto de acceso.')