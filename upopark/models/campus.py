from odoo import models, fields, api

class Campus(models.Model):
    _name = 'upopark.campus'
    _description = 'Campus Universitario'

    nombre = fields.Char(string='Nombre Campus', size=60, required=True)
    codigo = fields.Char(string='Código', size=9, required=True)
    direccion = fields.Char(string='Dirección', size=60, required=True)
    latitud = fields.Char(string='Latitud', size=9, required=True)
    longitud = fields.Char(string='Longitud', size=9, required=True)

    campus_organizacion = fields.Many2one('upopark.organizacion', string='Organización')
    campus_aparcamiento = fields.One2many('upopark.aparcamiento', 'aparcamiento_campus', string='Aparcamientos')

    num_aparcamientos = fields.Integer(compute='_aparcamientosTotales',string="Número de Aparcamientos",store=True)

    _sql_constraints = [
        ('nombre_unique', 'UNIQUE(nombre)', 'El nombre debe ser único.'),
        ('codigo_unique', 'UNIQUE(codigo)', 'El codigo debe ser único.'),
    ]

    @api.depends('campus_aparcamiento')
    def _aparcamientosTotales(self):
        for record in self:
            record.num_aparcamientos = len(record.campus_aparcamiento)

    def action_print_class(self):
        self.ensure_one()
        report = self.env.ref('upopark.action_upopark_campus_report',raise_if_not_found=False)
        if not report:
            report = self.env['ir.actions.report'].search(
                [('report_name','=','upopark.upopark_campus_template')], limit=1
            )
        
        if not report:
            from odoo.exceptions import UserError
            raise UserError(
                "No se encontró la accion del informe 'upopark.action_upopark_campus_report' "
                "ni un reporte con report_name='upopark.upopark_campus_template'."
            )
        
        return report.report_action(self)