from odoo import models, fields, api

class ResolucionAlegacion(models.Model):
    _name = 'upopark.resolucion_alegacion'
    _description = 'Resolución de Alegación'
    _rec_name = 'administrador_responsable'

    fecha_resolucion = fields.Datetime(string='Fecha de resolucion', required=True, default=fields.Datetime.now)
    dictamen_final = fields.Selection(
        [('estimada','Estimada (Multa anulada)'), ('desestimada', 'Desestimada (Multa mantenida)')],
        string="Dictamen final", required=True, default='desestimada')
    administrador_responsable = fields.Char(string='Administrador responsable', required=True)

    alegacion_id = fields.Many2one('upopark.alegacion', string='Alegacion', required=True)

    _sql_constraints = [('alegacion_uniq', 'unique(alegacion_id)', 'Ya existe una resolución para esa alegación.')]