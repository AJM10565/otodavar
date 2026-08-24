from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .matching import pool_for_need
from .models import BroadCategory, CanonicalTag, Need
from .normalization import normalize


@login_required
def dashboard(request):
    """List the user's needs and let them open each pool."""
    needs = (
        Need.objects.filter(user=request.user)
        .select_related("broad_category")
        .order_by("-created_at")
    )
    return render(request, "needs/dashboard.html", {"needs": needs})


@login_required
def register_need(request):
    categories = BroadCategory.objects.all()
    if request.method == "POST":
        category_id = request.POST.get("broad_category")
        raw_text = request.POST.get("sub_tags", "")
        if not category_id:
            return render(
                request,
                "needs/register.html",
                {"categories": categories, "error": "Please choose a category."},
            )
        category = get_object_or_404(BroadCategory, pk=category_id)
        need = Need.objects.create(
            user=request.user, broad_category=category, raw_text=raw_text
        )
        for tag in normalize(raw_text, category):
            need.canonical_tags.add(tag)
        return redirect("pool", public_id=need.public_id)
    return render(request, "needs/register.html", {"categories": categories})


@login_required
@require_POST
def suggest_tags(request):
    """HTMX typeahead: active canonical tags in a category matching a prefix.

    POST (not GET) so the typed term — which may be sensitive (e.g. "cancer") —
    travels in the request body and never lands in access logs, browser history,
    or Referer headers.
    """
    category_id = request.POST.get("broad_category")
    prefix = request.POST.get("q", "").strip()
    tags = []
    if category_id and prefix:
        tags = CanonicalTag.objects.filter(
            broad_category_id=category_id,
            status=CanonicalTag.STATUS_ACTIVE,
            name__icontains=prefix,
        )[:8]
    return render(request, "needs/_suggestions.html", {"tags": tags})


@login_required
def pool(request, public_id):
    need = get_object_or_404(
        Need.objects.select_related("broad_category"),
        public_id=public_id,
        user=request.user,  # ownership guard: only your own pools
    )
    members = pool_for_need(need)
    if not members:
        return render(
            request,
            "needs/empty_pool.html",
            {
                "need": need,
                "resource_links": need.broad_category.resource_links.all(),
            },
        )
    return render(request, "needs/pool.html", {"need": need, "members": members})
