"""Приоритет UA при выдаче подписки.

K.O. Gateway представляется как ``Happ/3.0 KOGateway/...``, чтобы панели
отдавали полный набор протоколов. Общий маркер ``happ`` не должен понижать
его до VLESS-списка — иначе в профиле приложения остаются только vless://.
"""

from app.services import vless_links
from app.services import sub_generator


def test_kogateway_ua_keeps_full_profile():
    ua = "Happ/3.0 KOGateway/1.0.0 (Android)"
    assert vless_links.wants_vless_links(ua) is False


def test_kogateway_ua_is_android_not_ios():
    assert sub_generator.detect_platform("Happ/3.0 KOGateway/1.0.0 (Android)") == "android"
    assert sub_generator.detect_platform("KOGateway/1.0 (Android)") == "android"


def test_kogateway_ua_other_platforms():
    assert sub_generator.detect_platform("Happ/3.0 KOGateway/1.0.0 (iOS)") == "ios"
    assert sub_generator.detect_platform("Happ/3.0 KOGateway/1.0.0 (Windows)") == "windows"


def test_plain_happ_still_gets_vless_list():
    assert vless_links.wants_vless_links("Happ/1.9 iPhone") is True


def test_explicit_format_wins_over_ua():
    ua = "Happ/3.0 KOGateway/1.0.0 (Android)"
    assert vless_links.wants_vless_links(ua, "vless") is True


def test_other_xray_clients_still_get_vless_list():
    for ua in ("v2rayNG/1.10.16", "Streisand/1.6 iOS", "Shadowrocket/2.2"):
        assert vless_links.wants_vless_links(ua) is True
