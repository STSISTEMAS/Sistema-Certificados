from pathlib import Path
import traceback

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

# 🔥 Jinja manual (SOLUCIÓN)
from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.services.qr_service import generate_qr
from app.services.pdf_service import generate_certificate_pdf

app = FastAPI()

# 📁 Base
BASE_DIR = Path(__file__).resolve().parent

# 🔥 Configuración Jinja (sin bug)
env = Environment(
    loader=FileSystemLoader(str(BASE_DIR / "app" / "templates")),
    autoescape=select_autoescape(["html", "xml"])
)

# 📁 Directorios generados
generated_pdf_dir = BASE_DIR / "generated" / "pdf"
generated_qr_dir = BASE_DIR / "generated" / "qr"

generated_pdf_dir.mkdir(parents=True, exist_ok=True)
generated_qr_dir.mkdir(parents=True, exist_ok=True)

# 📁 Static
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "app" / "static")), name="static")

# 📁 Archivos generados
app.mount("/generated", StaticFiles(directory=str(BASE_DIR / "generated")), name="generated")


# 🔹 GET - Mostrar formulario
@app.get("/", response_class=HTMLResponse)
def show_form(request: Request):
    try:
        template = env.get_template("form.html")
        html_content = template.render(
            request=request,
            success=False,
            error=None
        )
        return HTMLResponse(content=html_content)

    except Exception:
        print(traceback.format_exc())
        return HTMLResponse("<h1>Error cargando el formulario</h1>")


# 🔹 POST - Generar certificado
@app.post("/generate", response_class=HTMLResponse)
def generate_certificate(
    request: Request,
    student_name: str = Form(...),
    dni: str = Form(...),
    academic_hours: str = Form(...),
    issue_date: str = Form(...),
    description_text: str = Form(...),
    registry_number: str = Form(...),
):
    try:
        public_url = f"https://stenergyedu.com/Certificados/{registry_number}.pdf"

        qr_path = generated_qr_dir / f"{registry_number}.png"
        pdf_path = generated_pdf_dir / f"{registry_number}.pdf"

        front_template_path = BASE_DIR / "app" / "static" / "front.png"
        back_template_path = BASE_DIR / "app" / "static" / "back.png"

        # 🔹 Generar QR
        generate_qr(public_url, str(qr_path))

        # 🔹 Generar PDF
        generate_certificate_pdf(
            output_pdf=str(pdf_path),
            front_template_path=str(front_template_path),
            back_template_path=str(back_template_path),
            qr_path=str(qr_path),
            student_name=student_name,
            dni=dni,
            academic_hours=academic_hours,
            issue_date=issue_date,
            description_text=description_text,
            registry_number=registry_number,
        )

        template = env.get_template("form.html")
        html_content = template.render(
            request=request,
            success=True,
            error=None,
            registry_number=registry_number,
            public_url=public_url,
            download_url=f"/generated/pdf/{registry_number}.pdf"
        )

        return HTMLResponse(content=html_content)

    except Exception:
        print(traceback.format_exc())

        template = env.get_template("form.html")
        html_content = template.render(
            request=request,
            success=False,
            error="Error interno, revisa la consola"
        )

        return HTMLResponse(content=html_content)