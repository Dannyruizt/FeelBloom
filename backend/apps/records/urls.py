from rest_framework.routers import SimpleRouter

from .views import EmotionRecordViewSet

router = SimpleRouter()
router.register("", EmotionRecordViewSet, basename="records")

urlpatterns = router.urls
