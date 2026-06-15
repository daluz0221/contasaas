import { site } from "../config/site.config";

type JsonLd = Record<string, unknown>;

const absoluteUrl = (path: string) => new URL(path, site.seo.canonical).toString();

export const organizationSchema = (): JsonLd => ({
	"@context": "https://schema.org",
	"@type": "AccountingService",
	"@id": absoluteUrl("/#organization"),
	name: site.branding.legalName,
	alternateName: site.branding.name,
	url: site.seo.canonical,
	logo: absoluteUrl(site.branding.logoUrl),
	image: site.seo.ogImage,
	description: site.seo.metaDescription,
	telephone: site.contact.phone,
	email: site.contact.email,
	areaServed: {
		"@type": "Country",
		name: "Colombia",
	},
	address: {
		"@type": "PostalAddress",
		addressLocality: site.professional.location.city,
		addressCountry: site.professional.location.country,
		streetAddress: site.professional.location.addressLine,
	},
	founder: {
		"@type": "Person",
		name: site.professional.fullName,
		jobTitle: site.professional.title,
	},
});

export const websiteSchema = (): JsonLd => ({
	"@context": "https://schema.org",
	"@type": "WebSite",
	"@id": absoluteUrl("/#website"),
	name: site.seo.siteName,
	url: site.seo.canonical,
	inLanguage: "es-CO",
	publisher: {
		"@id": absoluteUrl("/#organization"),
	},
});

export const breadcrumbSchema = (items: Array<{ name: string; path: string }>): JsonLd => ({
	"@context": "https://schema.org",
	"@type": "BreadcrumbList",
	itemListElement: items.map((item, index) => ({
		"@type": "ListItem",
		position: index + 1,
		name: item.name,
		item: absoluteUrl(item.path),
	})),
});

export const serviceSchema = (service: { title: string; summary: string; slug: string }): JsonLd => ({
	"@context": "https://schema.org",
	"@type": "Service",
	name: service.title,
	description: service.summary,
	url: absoluteUrl(`/services/${service.slug}`),
	provider: {
		"@id": absoluteUrl("/#organization"),
	},
	areaServed: {
		"@type": "Country",
		name: "Colombia",
	},
	serviceType: "Servicios contables y tributarios",
});

export const faqPageSchema = (faqs: Array<{ question: string; answer: string }>): JsonLd => ({
	"@context": "https://schema.org",
	"@type": "FAQPage",
	mainEntity: faqs.map((faq) => ({
		"@type": "Question",
		name: faq.question,
		acceptedAnswer: {
			"@type": "Answer",
			text: faq.answer,
		},
	})),
});
