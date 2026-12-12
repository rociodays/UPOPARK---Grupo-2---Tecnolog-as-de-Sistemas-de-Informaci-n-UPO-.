from odoo import models, fields, api
from odoo.exceptions import ValidationError

class Estancia(models.Model):
    _name = 'upopark.estancia'
    _description = 'Estancia'
    _rec_name = 'referencia'

    referencia = fields.Char(string='Referencia', required=True)
    entrada = fields.Datetime(string='Entrada', required=True, default=fields.Datetime.now)
    salida = fields.Datetime(string='Salida')

    punto_acceso_entrada_id = fields.Many2one('upopark.punto_acceso', string='Punto de Acceso Entrada', ondelete='restrict', index=True)
    punto_acceso_salida_id = fields.Many2one('upopark.punto_acceso', string='Punto de Acceso Salida', ondelete='restrict', index=True)
    sesion_carga_id = fields.Many2one('upopark.sesion_recarga', string='Sesión de recarga', ondelete='set null')
    conector_id = fields.Many2one('upopark.conector', string='Conector', ondelete='restrict')
    cargo_id = fields.Many2one('upopark.cargo', string='Cargo', required=True, ondelete='cascade')
    estado_estancia_id = fields.Many2one('upopark.estado_estancia', string='Estado Estancia', required=True, ondelete='restrict')

    _sql_constraints = [('referencia_uniq', 'unique(referencia)', 'La referencia de la estancia debe ser única.')]

    @api.constrains('entrada', 'salida')
    def _check_fechas(self):
        for rec in self:
            if rec.salida and rec.salida <= rec.entrada:
                raise ValidationError('La fecha de salida debe ser posterior a la de entrada.')

    @api.constrains('referencia')
    def _check_referencia_estancia(self):
        for rec in self:
            if rec.referencia and len(rec.referencia.strip()) < 4:
                raise ValidationError('La referencia de la estancia debe tener al menos 4 caracteres.')

    @api.constrains('punto_acceso_entrada_id', 'punto_acceso_salida_id')
    def _check_tipo_puntos_acceso(self):
        for rec in self:
            if rec.punto_acceso_entrada_id and rec.punto_acceso_salida_id:
                if rec.punto_acceso_entrada_id.tipo != rec.punto_acceso_salida_id.tipo:
                    raise ValidationError(
                        'El punto de entrada y de salida deben ser del mismo tipo (vehículo o peatonal).')

    @api.constrains('entrada')
    def _check_entrada_no_futura(self):
        for rec in self:
            if rec.entrada and rec.entrada > fields.Datetime.now():
                raise ValidationError('La fecha de entrada no puede ser futura.')

    @api.onchange('referencia')
    def _onchange_referencia(self):
        if self.referencia:
            self.referencia = self.referencia.strip().upper()

    @api.onchange('sesion_carga_id')
    def _onchange_sesion_carga(self):
        if self.sesion_carga_id and self.sesion_carga_id.conector_id:
            self.conector_id = self.sesion_carga_id.conector_id

    def action_registrar_salida_ahora(self):
        for rec in self:
            if rec.salida:
                raise ValidationError('Esta estancia ya tiene registrada una hora de salida.')
            rec.write({'salida': fields.Datetime.now()})

    def action_vincular_conector_sesion(self):
        for rec in self:
            if rec.sesion_carga_id and rec.sesion_carga_id.conector_id:
                rec.conector_id = rec.sesion_carga_id.conector_id

    def obtener_minutos_estancia(self):
        self.ensure_one()
        fin = self.salida or fields.Datetime.now()
        return round((fin - self.entrada).total_seconds() / 60.0, 2) if self.entrada else 0.0