from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Conector(models.Model):
    _name = 'upopark.conector'
    _description = 'Conector de Estación'

    name = fields.Char(string='ID Conector (ej. CCS2-01)', required=True)
    potencia_kw = fields.Float(string='Potencia Máxima (kW)', required=True, default=22.0)

    estado_conector_id = fields.Many2one('upopark.estado_conector', string='Estado del Conector')
    estacion_id = fields.Many2one('upopark.estacion_recarga', string='Estación de Recarga', required=True)
    tipo_conector_id = fields.Many2one('upopark.tipo_conector', string='Tipo de Conector')
    fabricante_hardware_id = fields.Many2one('upopark.fabricante_hardware', string='Fabricante')

    sesion_ids = fields.One2many('upopark.sesion_recarga', 'conector_id', string='Historial de Sesiones')

    num_sesiones = fields.Integer(string='Nº Sesiones Realizadas', compute='_compute_estadisticas_conector', store=True)
    energia_total_kw = fields.Float(string='Energía Total Suministrada (kW)', compute='_compute_estadisticas_conector', store=True)

    _sql_constraints = [
        ('name_estacion_uniq', 'UNIQUE(name, estacion_id)', 'Ya existe un conector con ese identificador en esta estación.'),
        ('potencia_positiva_check', 'CHECK(potencia_kw > 0)', 'La potencia máxima del conector debe ser mayor que 0 kW.'),
    ]

    @api.depends('sesion_ids', 'sesion_ids.kw_consumidos')
    def _compute_estadisticas_conector(self):
        for record in self:
            record.num_sesiones = len(record.sesion_ids)
            record.energia_total_kw = sum(record.sesion_ids.mapped('kw_consumidos'))

    @api.onchange('name')
    def _onchange_name(self):
        if self.name:
            self.name = self.name.strip().upper()

    @api.onchange('tipo_conector_id')
    def _onchange_tipo_conector_id(self):
        if self.tipo_conector_id:
            if self.tipo_conector_id.corriente == 'cc':
                self.potencia_kw = 50.0
            elif self.tipo_conector_id.corriente == 'ca':
                self.potencia_kw = 22.0

    @api.constrains('potencia_kw')
    def _check_rango_potencia(self):
        for record in self:
            if record.potencia_kw <= 0 or record.potencia_kw > 500:
                raise ValidationError('La potencia del conector debe estar entre 0.1 kW y 500 kW.')