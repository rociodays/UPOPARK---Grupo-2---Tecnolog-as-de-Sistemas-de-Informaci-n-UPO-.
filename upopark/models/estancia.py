from odoo import models, fields, api

class Estancia(models.Model):
    _name = 'upopark.estancia'
    _description = 'Estancia'

    referencia = fields.Char(string='Referencia', required=True)
    entrada = fields.Datetime(string='Entrada', required=True, default=fields.Datetime.now)
    salida = fields.Datetime(string='Salida')

    punto_acceso_comienza_ids = fields.One2many('upopark.punto_acceso', 'estancia_comienza_id', string='Puntos de Acceso (Comienza)')
    punto_acceso_finaliza_ids = fields.One2many('upopark.punto_acceso', 'estancia_finaliza_id', string='Puntos de Acceso (Finaliza)')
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