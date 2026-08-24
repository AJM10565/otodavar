from django.conf import settings


def site_flags(request):
    banner = settings.OTODAVAR_TEST_BANNER
    if banner == "1":
        banner = (
            "Early test build — please don’t enter anything you wouldn’t want stored "
            "on a temporary test server. Data here may be wiped at any time."
        )
    return {"test_banner": banner}
