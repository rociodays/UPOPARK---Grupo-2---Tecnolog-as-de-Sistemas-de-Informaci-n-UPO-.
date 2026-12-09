from odoo import models, fields, api
from odoo.exceptions import ValidationError


class LineaCargo(models.Model):
    _name = 'upopark.linea_cargo'
    _description = 'Línea de Cargo / Facturación'

    name = fields.Char(string='Concepto de Cargo', required=True)
    importe_total = fields.Float(string='Importe Total (€)', required=True)

    sesion_id = fields.Many2one('upopark.sesion_recarga', string='Sesión Vinculada')
    tarifa_id = fields.Many2one('upopark.tarifa', string='Tarifa Aplicada', required=True)

    importe_calculado = fields.Float(string='Importe Estimado según Tarifa (€)', compute='_compute_importe_calculado', store=True)

    _sql_constraints = [
        ('importe_no_negativo_check', 'CHECK(importe_total >= 0)', 'El importe total de la línea de cargo no puede ser negativo.'),
    ]

    @api.depends('sesion_id.kw_consumidos', 'sesion_id.duracion_estimada_min', 'tarifa_id.precio_kw', 'tarifa_id.precio_minuto')
    def _compute_importe_calculado(self):
        for record in self:
            if record.sesion_id and record.tarifa_id:
                coste_kw = record.sesion_id.kw_consumidos * record.tarifa_id.precio_kw
                coste_tiempo = record.sesion_id.duracion_estimada_min * record.tarifa_id.precio_minuto
                record.importe_calculado = round(coste_kw + coste_tiempo, 2)
            else:
                record.importe_calculado = 0.0

    @api.onchange('sesion_id', 'tarifa_id')
    def _onchange_sesion_tarifa(self):
        if self.sesion_id and self.tarifa_id:
            coste_kw = self.sesion_id.kw_consumidos * self.tarifa_id.precio_kw
            coste_tiempo = self.sesion_id.duracion_estimada_min * self.tarifa_id.precio_minuto
            self.importe_total = round(coste_kw + coste_tiempo, 2)
            if not self.name:
                self.name = f"Recarga {self.sesion_id.name} ({self.tarifa_id.name})"

    @api.constrains('importe_total')
    def _check_importe_total(self):
        for record in self:
            if record.importe_total < 0:
                raise ValidationError('El importe total de la línea de cargo no puede ser negativo.')