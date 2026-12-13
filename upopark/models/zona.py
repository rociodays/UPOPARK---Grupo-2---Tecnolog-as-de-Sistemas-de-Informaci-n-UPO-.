from odoo import models, fields,api

class Zona(models.Model):
    _name = 'upopark.zona'
    _description = 'Una de las zonas en que se divide la universidad'

    nombre = fields.Char(string='Nombre Zona', size=60, required=True)
    codigo = fields.Char(string='Codigo', size=9, required=True)

    zona_nivel_acceso = fields.Many2one('upopark.nivel_acceso', string='Nivel de acceso requerido')
    zona_aparcamiento = fields.One2many('upopark.aparcamiento', 'aparcamiento_zona', string='Aparcamientos')

    num_aparcamientos = fields.Integer(compute='_aparcamientosTotales',string="Número de Aparcamientos",store=True)

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE(nombre)', 'El nombre debe ser único.'),
        ('codigo_unique', 'UNIQUE(codigo)', 'El codigo debe ser único.'),
    ]

    @api.depends('zona_aparcamiento')
    def _aparcamientosTotales(self):
        for record in self:
            record.num_aparcamientos = len(record.zona_aparcamiento)

    def action_print_class(self):
        self.ensure_one()
        report = self.env.ref('upopark.action_upopark_zona_report',raise_if_not_found=False)
        if not report:
            report = self.env['ir.actions.report'].search(
                [('report_name','=','upopark.upopark_zona_template')], limit=1
            )
        
        if not report:
            from odoo.exceptions import UserError
            raise UserError(
                "No se encontró la accion del informe 'upopark.action_upopark_zona_report' "
                "ni un reporte con report_name='upopark.upopark_zona_template'."
            )
        
        return report.report_action(self)