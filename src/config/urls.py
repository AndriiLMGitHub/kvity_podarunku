from django.contrib import admin
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns
from core import views as core_views


urlpatterns = [
    path('i18n/', include('django.conf.urls.i18n')),
    path('robots.txt', core_views.robots_txt, name='robots'),
    path('sitemap.xml', core_views.sitemap_xml, name='sitemap'),
]

urlpatterns += i18n_patterns(
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('contact/', include('modules.contact.urls')),
    path('blog/', include('modules.blog.urls')),
    path('shop/', include('modules.shop.urls')),
    
    
)

handler404 = 'core.views.custom_404_view'
handler500 = 'core.views.custom_500_view'
handler403 = 'core.views.custom_403_view'
handler400 = 'core.views.custom_400_view'
