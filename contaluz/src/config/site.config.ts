export const site = {
	branding: {
		name: "Contaluz",
		legalName: "Contaluz Consultoría Contable",
		logoUrl: "/favicon.svg",
		primaryColor: "#002366",
		secondaryColor: "#C5A021",
	},

	professional: {
		fullName: "Luz Angela Parra",
		title: "Contadora Pública",
		tarjetaJCC: "T.P. 158422-T",
		yearsOfExperience: 2,
		location: {
			city: "El Peñól",
			country: "Colombia",
			addressLine: "El Peñól, Antioquia",
		},
	},

	contact: {
		whatsapp: "573185324132",
		whatsappMessage: "Hola, vengo de la web de Contaluz y quiero agendar una consultoría contable.",
		email: "luzagomez@contaluz-asesores.com",
		phone: "+57 318 532 4132",
		workingHours: "Lunes a viernes 8:00 a.m. - 6:00 p.m.",
	},

	seo: {
		siteName: "Contaluz",
		metaTitle: "Contaluz | Asesoría contable y tributaria para pymes en Colombia",
		metaDescription:
			"Asesoría contable, tributaria, NIIF y nómina para pymes y personas naturales en Colombia. Acompañamiento profesional con enfoque claro y actualizado.",
		keywords: [
			"contador público en Colombia",
			"asesoría tributaria para pymes",
			"contabilidad para pymes",
			"declaración de renta Colombia",
			"implementación NIIF",
		],
		ogImage: "https://images.unsplash.com/photo-1497366216548-37526070297c?auto=format&fit=crop&w=1200&h=630&q=80",
		canonical: "https://contaluz-asesores.com",
	},

	services: [
		{
			slug: "tributario",
			title: "Asesoría Tributaria Integral",
			summary: "Planeación fiscal, declaraciones y cumplimiento normativo ante la DIAN.",
		},
		{
			slug: "contabilidad-pymes",
			title: "Contabilidad Estratégica para Pymes",
			summary: "Reportes confiables y gestión contable para tomar mejores decisiones.",
		},
		{
			slug: "niif",
			title: "Implementación NIIF",
			summary: "Convergencia técnica y estandarización de información financiera.",
		},
		{
			slug: "nomina",
			title: "Gestión de Nómina y Seguridad Social",
			summary: "Liquidaciones, novedades y obligaciones laborales con control oportuno.",
		},
		{
			slug: "renta",
			title: "Declaración de Renta",
			summary: "Acompañamiento para personas naturales y empresas con foco en transparencia fiscal.",
		},
		{
			slug: "auditoria",
			title: "Auditoría Financiera",
			summary: "Evaluación independiente de estados financieros y controles internos.",
		},
	],

	sectors: ["Pymes", "Personas naturales", "Retail", "Salud", "Servicios profesionales"],
} as const;