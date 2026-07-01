import json
from urllib.parse import urljoin


def absolute_url(site, path):
    return urljoin(site["seo"]["canonical"], path)


def organization_schema(site):
    return {
        "@context": "https://schema.org",
        "@type": "AccountingService",
        "@id": absolute_url(site, "/#organization"),
        "name": site["branding"]["legal_name"],
        "alternateName": site["branding"]["name"],
        "url": site["seo"]["canonical"],
        "logo": absolute_url(site, "/static/img/favicon.svg"),
        "image": site["seo"]["og_image"],
        "description": site["seo"]["meta_description"],
        "telephone": site["contact"]["phone"],
        "email": site["contact"]["email"],
        "areaServed": {"@type": "Country", "name": "Colombia"},
        "address": {
            "@type": "PostalAddress",
            "addressLocality": site["professional"]["location"]["city"],
            "addressCountry": site["professional"]["location"]["country"],
            "streetAddress": site["professional"]["location"]["address_line"],
        },
        "founder": {
            "@type": "Person",
            "name": site["professional"]["full_name"],
            "jobTitle": site["professional"]["title"],
        },
    }

def website_schema(site):
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": absolute_url(site, "/#website"),
        "name": site["seo"]["site_name"],
        "url": site["seo"]["canonical"],
        "inLanguage": "es-CO",
        "publisher": {"@id": absolute_url(site, "/#organization")},
    }


def breadcrumb_schema(site, items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": index + 1,
                "name": item["name"],
                "item": absolute_url(site, item["path"]),
            }
            for index, item in enumerate(items)
        ],
    }

def service_schema(site, service):
    return {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": service.title,
        "description": service.summary,
        "url": absolute_url(site, f"/services/{service.slug}"),
        "provider": {"@id": absolute_url(site, "/#organization")},
        "areaServed": {"@type": "Country", "name": "Colombia"},
        "serviceType": "Servicios contables y tributarios",
    }

def blog_posting_schema(site, post):  # cambio fase 4
    return {  # cambio fase 4
        "@context": "https://schema.org",  # cambio fase 4
        "@type": "BlogPosting",  # cambio fase 4
        "headline": post.title,  # cambio fase 4
        "description": post.excerpt or post.seo_description,  # cambio fase 4
        "url": absolute_url(site, f"/blog/{post.slug}"),  # cambio fase 4
        "datePublished": post.published_at.isoformat() if post.published_at else None,  # cambio fase 4
        "dateModified": post.updated_at.isoformat(),  # cambio fase 4
        "publisher": {"@id": absolute_url(site, "/#organization")},  # cambio fase 4
    }  # cambio fase 4

def faq_page_schema(faqs):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": faq.question,
                "acceptedAnswer": {"@type": "Answer", "text": faq.answer},
            }
            for faq in faqs
        ],
    }


def serialize_json_ld(site, schemas):
    base_schemas = [organization_schema(site), website_schema(site)]
    page_schemas = schemas if isinstance(schemas, list) else [schemas]
    return [
        json.dumps(schema, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        for schema in [*base_schemas, *page_schemas]
        if schema
    ]
