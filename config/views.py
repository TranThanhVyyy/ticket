from django.conf import settings
from django.http import FileResponse, Http404


def react_app(request):
    index_path = settings.BASE_DIR / "frontend" / "dist" / "frontend" / "index.html"
    if not index_path.is_file():
        raise Http404("React app is not built. Run npm run build in frontend/.")
    return FileResponse(index_path.open("rb"), content_type="text/html")
