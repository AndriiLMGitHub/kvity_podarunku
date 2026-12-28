import logging
from django.urls import reverse
from django.utils.html import escape
from django.http import HttpResponse

from django.utils import timezone
from django.shortcuts import render
from django import http
from django.views.decorators.cache import cache_page

from modules.blog.models import BlogPost
from modules.portfolio.models import PortfolioWork
from modules.reviews.models import Testimonial
from modules.shop.models import Category, Product


logger = logging.getLogger(__name__)

# Main page view
def home_view(request: http.HttpRequest) -> http.HttpResponse:
    """
    Відображає головну сторінку сайту.
    """
    logger.info("Homepage requested")
    categories = Category.objects.filter(is_active=True, parent=None).order_by('sort_order')
    portfolio_works = PortfolioWork.objects.filter(is_published=True).order_by('order')
    posts = BlogPost.objects.filter(
        is_published=True,
        published_at__lte=timezone.now(),
    ).order_by('-published_at')[:3]
    testimonials = Testimonial.objects.filter(is_published=True).order_by('order')
    context = {
        'categories': categories,
        'portfolio_works': portfolio_works,
        'latest_posts': posts,
        'testimonials': testimonials,
    }
    return render(request, 'pages/index.html', context)


# Error handlers
def custom_404_view(request: http.HttpRequest, exception=None) -> http.HttpResponseNotFound:
    logger.warning(f"404 Not Found: {request.path}")
    return render(request, 'errors/404.html', status=404)

def custom_403_view(request: http.HttpRequest, exception=None) -> http.HttpResponseForbidden:
    logger.warning(f"403 Forbidden: {request.user} спробував отримати доступ до {request.path}")
    return render(request, 'errors/403.html', status=403)

def custom_400_view(request: http.HttpRequest, exception=None) -> http.HttpResponseBadRequest:
    logger.warning(f"400 Bad Request: {request.path}")
    return render(request, 'errors/400.html', status=400)

def custom_500_view(request: http.HttpRequest) -> http.HttpResponseServerError:
    logger.error(f"500 Server Error на шляху {request.path}")
    return render(request, 'errors/500.html', status=500)


def robots_txt(request: http.HttpRequest) -> HttpResponse:
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin/\n"
        "Disallow: /i18n/\n"
        "\n"
        "Sitemap: https://kvity-podarunky.com.ua/sitemap.xml\n"
    )
    return HttpResponse(content, content_type="text/plain")


@cache_page(60 * 60)
def sitemap_xml(request: http.HttpRequest) -> HttpResponse:
    urls = []

    def add(location, lastmod=None, priority="0.5", changefreq="weekly"):
        lastmod_xml = f"<lastmod>{lastmod.isoformat()}</lastmod>" if lastmod else ""
        urls.append(
            "<url>"
            f"<loc>https://kvity-podarunky.com.ua{escape(location)}</loc>"
            f"{lastmod_xml}"
            f"<changefreq>{changefreq}</changefreq>"
            f"<priority>{priority}</priority>"
            "</url>"
        )

    add(reverse("index"), priority="1.0", changefreq="daily")
    add(reverse("about"), priority="0.7")
    add(reverse("faq"), priority="0.6")
    add(reverse("delivery_payment"), priority="0.6")
    add(reverse("contact"), priority="0.7")
    add(reverse("product_list"), priority="0.9", changefreq="daily")
    add(reverse("blog_list"), priority="0.7", changefreq="daily")

    for category in Category.objects.filter(is_active=True):
        add(
            reverse("category_detail", kwargs={"category_slug": category.slug}),
            priority="0.8",
            changefreq="weekly",
        )

    for product in Product.objects.filter(is_active=True, category__is_active=True).select_related("category"):
        add(
            reverse("product_detail", kwargs={"slug": product.slug}),
            lastmod=product.updated_at,
            priority="0.8",
            changefreq="daily",
        )

    for post in BlogPost.objects.filter(is_published=True, published_at__lte=timezone.now()):
        add(
            reverse("blog_detail", kwargs={"slug": post.slug}),
            lastmod=post.updated_at,
            priority="0.7",
            changefreq="weekly",
        )

    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(urls)
        + "</urlset>"
    )
    return HttpResponse(xml, content_type="application/xml")