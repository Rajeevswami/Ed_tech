from django.http import JsonResponse


def health_check(request):
    """
    Lightweight liveness endpoint for load balancers / PaaS healthchecks
    (Render, Railway, Docker HEALTHCHECK, k8s probes).
    Deliberately has no auth and no DB query so it never false-fails
    during a brief DB hiccup — use /api/v1/ or a dedicated readiness
    check if you need DB connectivity verification.
    """
    return JsonResponse({"status": "ok"})
