from odoo import models, fields, api
from odoo.exceptions import ValidationError

class MotivoRestriccion(models.Model):
    _name = 'upopark.motivo_restriccion'
    _description = 'Motivo de Restriccion'

    name = fields.Selection(
        [('impago', 'Impago'), ('sancion', 'Sancion'),('no_autorizado', 'Vehículo no autorizado'), ('otro', 'Otro motivo')],
        string='Motivo Restriccion', required=True)
    descripcion = fields.Text(string='Descripcion')

    restriccion_ids = fields.One2many(
        'upopark.restriccion_acceso', 'motivo_restriccion_id', string='Restricciones Aplicadas')

    _sql_constraints = [('name_uniq', 'UNIQUE(name)', 'El motivo de restriccion ya esta registrado.')]

    nRestricciones = fields.Integer(string='Numero Restricciones', compute='_nRestricciones',store=True)
    bActivo = fields.Boolean(string='Activo', compute='_bActivo', store=True)

    #Validacion 1

    @api.constrains('descripcion')
    def _check_longitud_descripcion_motivo(self):
        for record in self:
            if record.descripcion and not 5 <= len(record.descripcion) <= 250:
                raise ValidationError('La descripcion del motivo debe tener entre 5 y 250 caracteres.')

    #Validacion 2

    @api.constrains('name','descripcion')
    def _check_descripcion_motivo(self):
        for record in self:
            if record.name == 'otro' and not record.descripcion:
                raise ValidationError('La descripcion del motivo otro es obligatoria.')

    #Validacion 3

    @api.constrains('descripcion')
    def _check_descripcion(self):
        for record in self:
            if record.descripcion and record.descripcion == record.name:
                raise ValidationError('La descripcion no puede ser identica al motivo.')

    #Validacion 4

    @api.constrains('descripcion')
    def _check_descripcion_uso(self):
        for record in self:
            if record.restriccion_ids and not record.descripcion:
                raise ValidationError('La descripcion es obligatoria si hay restricciones asociadas.')

    #Validacion 5

    @api.constrains('nRestricciones')
    def _check_nRestricciones(self):
        for record in self:
            if record.nRestricciones < 0:
                raise ValidationError('El numero de restricciones no puede ser negativo.')

    #Regla negocio 1

    @api.depends('restriccion_ids')
    def _nRestricciones(self):
        for record in self:
            record.nRestricciones = len(record.restriccion_ids)

    #Regla negocio 2

    @api.depends('nRestricciones')
    def _bActivo(self):
        for record in self:
            if record.nRestricciones > 0:
                record.bActivo = True
            else:
                record.bActivo = False

    #Regla negocio 3

    @api.model
    def cambiar_descripcion(self, motivo_id, nueva_descripcion):
        motivo = self.browse(motivo_id)
        if not motivo.exists():
            raise ValidationError('El motivo no existe.')
        
        motivo.write({'descripcion': nueva_descripcion})

    #Regla negocio 4

    @api.model
    def eliminar_motivo(self, motivo_id):
        motivo = self.browse(motivo_id)
        if not motivo.exists():
            raise ValidationError('El motivo no existe.')
        
        if motivo.restriccion_ids:
            raise ValidationError('El motivo tiene restricciones asociadas.')
        
        motivo.unlink()

    #Regla negocio 5

    @api.model
    def eliminar_restricciones_asociadas(self, motivo_id):
        motivo = self.browse(motivo_id)
        if not motivo.exists():
            raise ValidationError('El motivo no existe.')
        
        motivo.restriccion_ids.unlink()