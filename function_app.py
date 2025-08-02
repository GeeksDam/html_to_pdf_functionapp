import azure.functions as func
import logging
import io
import base64
from xhtml2pdf import pisa

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

@app.route(route="html_to_pdf")
def html_to_pdf(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Python HTTP trigger function processed a request.')

    html_content = req.params.get('html')
    if not html_content:
        try:
            req_body = req.get_json()
        except ValueError:
            req_body = None
        if req_body:
            html_content = req_body.get('html')

    if not html_content:
        return func.HttpResponse(
            "Please provide HTML content in the 'html' query parameter or in the JSON body.",
            status_code=400
        )

    pdf_stream = io.BytesIO()
    try:
        pisa_status = pisa.CreatePDF(html_content, dest=pdf_stream)
        if pisa_status.err:
            error_msg = "PDF generation failed. Check your HTML and image data."
            logging.error(error_msg)
            return func.HttpResponse(error_msg, status_code=400)
    except Exception as e:
        error_msg = f"PDF generation error: {str(e)}"
        logging.error(error_msg)
        return func.HttpResponse(error_msg, status_code=400)

    pdf_stream.seek(0)
    return func.HttpResponse(
        pdf_stream.read(),
        mimetype="application/pdf",
        status_code=200,
        headers={"Content-Disposition": "attachment; filename=output.pdf"}
    )