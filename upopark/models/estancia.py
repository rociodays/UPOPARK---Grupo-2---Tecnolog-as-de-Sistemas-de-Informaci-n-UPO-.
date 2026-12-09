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