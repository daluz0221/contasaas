import json
from urllib.parse import urljoin

from .data import SITE


def absolute_url(path):
    return urljoin(SITE["seo"]["canonical"], path)


def organization_schema():
    return {
        "@context": "https://schema.org",
        "@type": "AccountingService",
        "@id": absolute_url("/#organization"),
        "name": SITE["branding"]["legal_name"],
        "alternateName": SITE["branding"]["name"],
        "url": SITE["seo"]["canonical"],
        "logo": absolute_url("/static/img/favicon.svg"),
        "image": SITE["seo"]["og_image"],
        "description": SITE["seo"]["meta_description"],
        "telephone": SITE["contact"]["phone"],
        "email": SITE["contact"]["email"],
        "areaServed": {"@type": "Country", "name": "Colombia"},
        "address": {
            "@type": "PostalAddress",
            "addressLocality": SITE["professional"]["location"]["city"],
            "addressCountry": SITE["professional"]["location"]["country"],
            "streetAddress": SITE["professional"]["location"]["address_line"],
        },
        "founder": {
            "@type": "Person",
            "name": SITE["professional"]["full_name"],
            "jobTitle": SITE["professional"]["title"],
        },
    }


def website_schema():
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": absolute_url("/#website"),
        "name": SITE["seo"]["site_name"],
        "url": SITE["seo"]["canonical"],
        "inLanguage": "es-CO",
        "publisher": {"@id": absolute_url("/#organization")},
    }


def breadcrumb_schema(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": index + 1,
                "name": item["name"],
                "item": absolute_url(item["path"]),
            }
            for index, item in enumerate(items)
        ],
    }


def service_schema(service):
    return {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": service["title"],
        "description": service["summary"],
        "url": absolute_url(f"/services/{service['slug']}"),
        "provider": {"@id": absolute_url("/#organization")},
        "areaServed": {"@type": "Country", "name": "Colombia"},
        "serviceType": "Servicios contables y tributarios",
    }


def faq_page_schema(faqs):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": faq["question"],
                "acceptedAnswer": {"@type": "Answer", "text": faq["answer"]},
            }
            for faq in faqs
        ],
    }


def serialize_json_ld(schemas):
    base_schemas = [organization_schema(), website_schema()]
    page_schemas = schemas if isinstance(schemas, list) else [schemas]
    return [
        json.dumps(schema, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        for schema in [*base_schemas, *page_schemas]
        if schema
    ]
