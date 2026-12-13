from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ResumenDiario(models.Model):
    _name = 'upopark.resumen_diario'
    _description = 'Resumen Diario de Ocupación'
    _rec_name = 'dia'

    dia = fields.Date(string='Día', required=True)
    min_ocup = fields.Integer(string='Ocupación Mínima')
    pico_ocup = fields.Integer(string='Pico de Ocupación')
    ratio_med = fields.Float(string='Ratio Medio')
    
    estancia_id = fields.Many2one('upopark.estancia', string='Estancia', ondelete='cascade')

    rango_ocupacion = fields.Integer(string='Rango de Ocupación', compute='_compute_rango_ocupacion', store=True)

    _sql_constraints = [
        ('dia_estancia_uniq', 'UNIQUE(dia, estancia_id)', 'Ya existe un resumen para esta estancia en este día.'),
    ]

    @api.depends('pico_ocup', 'min_ocup')
    def _compute_rango_ocupacion(self):
        for record in self:
            record.rango_ocupacion = (record.pico_ocup or 0) - (record.min_ocup or 0)

    @api.onchange('dia')
    def _onchange_dia(self):
        if self.dia and self.dia > fields.Date.today():
            self.dia = fields.Date.today()
            raise ValidationError('No puedes crear un resumen para una fecha futura.')

    @api.constrains('pico_ocup', 'min_ocup')
    def _check_ocupacion(self):
        for record in self:
            if record.pico_ocup and record.min_ocup and record.pico_ocup < record.min_ocup:
                raise ValidationError('El pico de ocupación no puede ser menor que la ocupación mínima.')

    @api.constrains('min_ocup', 'pico_ocup', 'ratio_med')
    def _check_valores_negativos(self):
        for record in self:
            if (record.min_ocup or 0) < 0 or (record.pico_ocup or 0) < 0 or (record.ratio_med or 0) < 0:
                raise ValidationError('Los valores no pueden ser negativos.')

    @api.constrains('ratio_med')
    def _check_ratio_porcentaje(self):
        for record in self:
            if record.ratio_med and record.ratio_med > 100:
                raise ValidationError('El ratio medio no puede superar el 100%.')

    @api.constrains('dia')
    def _check_dia_futuro(self):
        for record in self:
            if record.dia and record.dia > fields.Date.today():
                raise ValidationError('El día del resumen no puede estar en el futuro.')

    @api.constrains('dia')
    def _check_dia_antiguo(self):
        from datetime import date, timedelta
        for record in self:
            if record.dia and record.dia < (date.today() - timedelta(days=365)):
                raise ValidationError('No puedes registrar resúmenes de hace más de 1 año.')

    @api.model
    def cambiar_min_ocup(self, resumen_id, nueva_ocup):
        resumen = self.browse(resumen_id)
        if resumen.exists():
            resumen.write({'min_ocup': nueva_ocup})

    @api.model
    def eliminar_resumen_seguro(self, resumen_id):
        resumen = self.browse(resumen_id)
        if resumen.exists():
            resumen.unlink()

    @api.model
    def obtener_resumen_por_estancia(self, estancia_id):
        return self.search([('estancia_id', '=', estancia_id)], order='dia desc')

    @api.model
    def cambiar_ratio_manual(self, resumen_id, nuevo_ratio):
        resumen = self.browse(resumen_id)
        if resumen.exists():
            resumen.write({'ratio_med': nuevo_ratio})
