from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path('admin/', admin.site.urls),  # ✅ FIXED

    # ✅ JWT LOGIN (OPTIONAL)
    path('api/token/', TokenObtainPairView.as_view()),

    # ✅ REFRESH TOKEN
    path('api/token/refresh/', TokenRefreshView.as_view()),

    # ✅ YOUR APP
    path('api/', include('empapp.urls')),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)