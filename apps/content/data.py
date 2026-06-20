SITE = {
    "branding": {
        "name": "Contaluz",
        "legal_name": "Contaluz Consultoria Contable",
        "logo_url": "img/favicon.svg",
        "primary_color": "#002366",
        "secondary_color": "#C5A021",
    },
    "professional": {
        "full_name": "Luz Angela Parra",
        "title": "Contadora Publica",
        "tarjeta_jcc": "T.P. 158422-T",
        "years_of_experience": 2,
        "location": {
            "city": "El Penol",
            "country": "Colombia",
            "address_line": "El Penol, Antioquia",
        },
    },
    "contact": {
        "whatsapp": "573185324132",
        "whatsapp_message": "Hola, vengo de la web de Contaluz y quiero agendar una consultoria contable.",
        "email": "luzagomez@contaluz-asesores.com",
        "phone": "+57 318 532 4132",
        "working_hours": "Lunes a viernes 8:00 a.m. - 6:00 p.m.",
    },
    "seo": {
        "site_name": "Contaluz",
        "meta_title": "Contaluz | Asesoria contable y tributaria para pymes en Colombia",
        "meta_description": (
            "Asesoria contable, tributaria, NIIF y nomina para pymes y personas naturales en Colombia. "
            "Acompanamiento profesional con enfoque claro y actualizado."
        ),
        "keywords": [
            "contador publico en Colombia",
            "asesoria tributaria para pymes",
            "contabilidad para pymes",
            "declaracion de renta Colombia",
            "implementacion NIIF",
        ],
        "og_image": "https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=1200&h=630&q=80",
        "canonical": "https://contaluz-asesores.com",
    },
    "sectors": ["Pymes", "Personas naturales", "Retail", "Salud", "Servicios profesionales"],
}

SERVICES = [
    {
        "slug": "tributario",
        "title": "Asesoria Tributaria Integral",
        "summary": "Planeacion fiscal, declaraciones y cumplimiento normativo ante la DIAN.",
        "short_title": "Tributario",
        "audience": "Persona / Pyme",
        "filters": ["pyme", "persona"],
        "description": "Optimizacion de la carga impositiva bajo estricto cumplimiento legal vigente.",
        "subtitle": "Optimice su carga fiscal y garantice el cumplimiento normativo con una estrategia disenada para el contexto legal colombiano.",
    },
    {
        "slug": "contabilidad-pymes",
        "title": "Contabilidad Estrategica para Pymes",
        "summary": "Reportes confiables y gestion contable para tomar mejores decisiones.",
        "short_title": "Contabilidad Pymes",
        "audience": "Pyme",
        "filters": ["pyme"],
        "description": "Gestion contable integral disenada para fortalecer el crecimiento de la pequena empresa.",
        "subtitle": "Construimos reportes confiables para mejorar decisiones financieras y sostener el crecimiento de su operacion.",
    },
    {
        "slug": "niif",
        "title": "Implementacion NIIF",
        "summary": "Convergencia tecnica y estandarizacion de informacion financiera.",
        "short_title": "NIIF",
        "audience": "Pyme",
        "filters": ["pyme"],
        "description": "Implementacion y convergencia a estandares internacionales para reportes financieros globales.",
        "subtitle": "Convergencia tecnica para estandarizar informacion y elevar la calidad de la gestion financiera.",
    },
    {
        "slug": "nomina",
        "title": "Gestion de Nomina y Seguridad Social",
        "summary": "Liquidaciones, novedades y obligaciones laborales con control oportuno.",
        "short_title": "Nomina",
        "audience": "Pyme",
        "filters": ["pyme"],
        "description": "Administracion precisa de capital humano, liquidaciones y seguridad social integral.",
        "subtitle": "Control riguroso de novedades, liquidaciones y obligaciones para proteger la operacion y el equipo humano.",
    },
    {
        "slug": "renta",
        "title": "Declaracion de Renta",
        "summary": "Acompanamiento para personas naturales y empresas con foco en transparencia fiscal.",
        "short_title": "Declaracion de Renta",
        "audience": "Persona Natural",
        "filters": ["persona"],
        "description": "Asesoria especializada para personas naturales, garantizando transparencia y ahorro fiscal.",
        "subtitle": "Acompanamiento experto para personas naturales y empresas con foco en transparencia y optimizacion fiscal.",
    },
    {
        "slug": "auditoria",
        "title": "Auditoria Financiera",
        "summary": "Evaluacion independiente de estados financieros y controles internos.",
        "short_title": "Auditoria",
        "audience": "Pyme",
        "filters": ["pyme"],
        "description": "Evaluacion critica e independiente de estados financieros para asegurar integridad institucional.",
        "subtitle": "Evaluacion independiente para fortalecer controles internos y credibilidad institucional.",
    },
]

HOME_SERVICES = SERVICES[:4]

ECONOMIC_INDICATORS = [
    {"label": "UVT 2026", "value": "$49.799", "validity": "Vigencia: 2026", "source": "Fuente: DIAN"},
    {"label": "SMMLV 2026", "value": "$1.750.905", "validity": "Vigencia: 2026", "source": "Fuente: MinTrabajo"},
    {"label": "Auxilio transporte 2026", "value": "$249.095", "validity": "Vigencia: 2026", "source": "Fuente: MinTrabajo"},
    {"label": "Tasa de usura", "value": "28,65% E.A.", "validity": "Actualizado: mayo 2026", "source": "Fuente: Superfinanciera"},
    {"label": "Interes moratorio DIAN", "value": "31,11% E.A.", "validity": "Actualizado: mayo 2026", "source": "Fuente: DIAN"},
]

FOOTER_INDICATORS = ECONOMIC_INDICATORS[:2] + [ECONOMIC_INDICATORS[3]]

ONBOARDING_STEPS = [
    {
        "number": "01",
        "title": "Diagnostico inicial",
        "badge": "Inicio del proceso",
        "description": "Realizamos una conversacion de diagnostico para entender su situacion actual, principales riesgos tributarios y objetivos de corto y mediano plazo.",
    },
    {
        "number": "02",
        "title": "Propuesta personalizada",
        "badge": "Alcance y honorarios",
        "description": "Presentamos una propuesta formal con alcance definido, honorarios, cronograma de trabajo y responsabilidades de ambas partes para iniciar con seguridad.",
    },
    {
        "number": "03",
        "title": "Ejecucion y acompanamiento",
        "badge": "Gestion activa",
        "description": "Implementamos el plan contable y tributario con seguimiento periodico, resolucion de requerimientos y comunicacion continua para la toma de decisiones.",
    },
    {
        "number": "04",
        "title": "Cierre y seguimiento",
        "badge": "Continuidad",
        "description": "Entregamos soportes y conclusiones del periodo, dejando una ruta de seguimiento para mantener cumplimiento y control en las siguientes etapas.",
    },
]

TESTIMONIALS = [
    {
        "quote": "La claridad que CPA Consultoria ha traido a nuestras finanzas es invaluable. Su puntualidad en los reportes nos permite enfocarnos en crecer el negocio.",
        "author": "Ricardo Mendoza",
        "role": "Gerente, Innovatech SAS",
    },
    {
        "quote": "Encontrar un contador con tal rigor matematico y a la vez tanta cercania humana es dificil en Colombia. Es nuestro aliado estrategico.",
        "author": "Elena Suarez",
        "role": "Directora, Salud & Vida",
    },
]

SERVICE_FAQS = [
    {
        "question": "Con cuanta anterioridad debo iniciar el proceso?",
        "answer": "Idealmente entre 4 y 6 semanas antes del vencimiento para garantizar analisis completo.",
    },
    {
        "question": "Que sucede si tengo una sancion pendiente con la DIAN?",
        "answer": "Disenamos un plan de regularizacion y estrategia de mitigacion de impactos con enfoque legal.",
    },
]

LEGAL_LAST_UPDATED = "Mayo de 2026"
