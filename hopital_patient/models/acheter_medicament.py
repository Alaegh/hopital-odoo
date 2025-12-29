from odoo import models, fields, api
import PyPDF2
import base64
import io
import logging
# import pdfplumber


_logger = logging.getLogger(__name__)
class acheter_medicament(models.Model):
    _name = 'acheter_medicament'
    _description = ''

    pdf_file = fields.Binary(string='PDF File', attachment=True)
    medication_ids = fields.One2many('taritement_medicament_line', 'upload_id', string='Medications')

    @api.model
    def create(self, vals):
        record = super(acheter_medicament, self).create(vals)
        if 'pdf_file' in vals:
            record.read_pdf_file()
        return record

    def write(self, vals):
        result = super(acheter_medicament, self).write(vals)
        if 'pdf_file' in vals:
            self.read_pdf_file()
        return result

    def read_pdf_file(self):
     for record in self:
        if record.pdf_file:
            try:
                pdf_data = base64.b64decode(record.pdf_file)
                with pdfplumber.open(io.BytesIO(pdf_data)) as pdf:
                    medications = []
                    _logger.info('PDF file found, extracting text.')

                    for page_num, page in enumerate(pdf.pages):
                        text = page.extract_text()
                        print(f"Extracted text from page {page_num + 1}: {text}")
                        _logger.info(f'Extracted text from page {page_num + 1}: {text}')
                        
                        # Traitement du texte pour extraire les informations sur les médicaments
                        start_processing = False  # Indique si nous devons commencer à extraire les médicaments
                        for line in text.split('\n'):
                            if start_processing:
                                if line.strip():
                                    medications.append((0, 0, {'medicament_name': line.strip()}))
                            elif line.strip().startswith("Les Medicaments Recommandés:"):
                                start_processing = True

                    if medications:
                        record.write({'medication_ids': [(5, 0, 0)] + medications})  # Clear existing records and add new ones
                        _logger.info(f'Medications written to record: {medications}')
                    else:
                        _logger.warning('No medications found in the PDF.')
            except Exception as e:
                _logger.error(f"Error reading PDF: {e}")