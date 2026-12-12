from odoo import models, fields, api
from odoo.exceptions import ValidationError

class EstadoPermiso(models.Model):
    _name = 'upopark.estado_permiso'
    _description = 'Estado Permiso'
    _rec_name = 'estado'

    estado = fields.Selection(
        [('aprobado', 'Aprobado'), ('denegado', 'Denegado'), ('pendiente', 'Pendiente')],
        string='Estado', required=True, default='aprobado')
    descripcion = fields.Char(string='Descripcion')

    permiso_acceso_id = fields.Many2one('upopark.permiso_acceso', string='Permiso de Acceso', required=True, ondelete='cascade')

    _sql_constraints = [
        ('permiso_unico', 'unique(permiso_acceso_id)', 'Este permiso ya tiene un estado administrativo registrado.'),
    ]

    @api.constrains('estado', 'descripcion')
    def _check_descripcion_denegado(self):
        for rec in self:
            if rec.estado == 'denegado' and (not rec.descripcion or len(rec.descripcion.strip()) < 8):
                raise ValidationError('Si el permiso es denegado debes indicar un motivo de al menos 8 caracteres.')

    @api.constrains('descripcion')
    def _check_longitud_descripcion(self):
        for rec in self:
            if rec.descripcion and len(rec.descripcion) > 250:
                raise ValidationError('La descripción no puede superar los 250 caracteres.')

    @api.constrains('estado', 'permiso_acceso_id')
    def _check_permiso_no_caducado_al_aprobar(self):
        for rec in self:
            if rec.estado == 'aprobado' and rec.permiso_acceso_id.fecha_fin and rec.permiso_acceso_id.fecha_fin < fields.Datetime.now():
                raise ValidationError('No se puede aprobar un permiso cuya fecha de validez ya ha expirado.')

    @api.constrains('estado', 'descripcion')
    def _check_descripcion_distinta_estado(self):
        for rec in self:
            if rec.descripcion and rec.descripcion.strip().lower() == rec.estado:
                raise ValidationError('La descripción no puede ser idéntica al nombre del estado.')

    @api.onchange('estado')
    def _onchange_estado(self):
        if self.estado == 'aprobado' and not self.descripcion:
            self.descripcion = 'Permiso verificado y autorizado por control de accesos.'

    @api.onchange('permiso_acceso_id')
    def _onchange_permiso_acceso(self):
        if self.permiso_acceso_id and not self.descripcion:
            self.descripcion = f'Revisión administrativa para {self.permiso_acceso_id.name}'

    def action_aprobar(self):
        self.write({'estado': 'aprobado'})

    def action_denegar(self):
        for rec in self:
            if not rec.descripcion:
                rec.descripcion = 'Denegado por incumplimiento de normativa de acceso.'
            rec.estado = 'denegado'

    def action_dejar_pendiente(self):
        self.write({'estado': 'pendiente'})