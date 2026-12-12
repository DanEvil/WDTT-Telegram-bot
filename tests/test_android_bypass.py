"""Обход VPN для приложений, которые не работают под туннелем."""

import json

from app.services import sub_generator as sg

CFG = {
    "VLESS_ENABLED": True,
    "VLESS_SERVER": "vpn.example.test",
    "VLESS_PORT": 443,
    "VLESS_UUID": "00000000-0000-4000-8000-000000000001",
    "VLESS_SECURITY": "reality",
    "VLESS_PROTOCOL": "tcp",
    "VLESS_TLS": True,
    "VLESS_SNI": "ya.ru",
    "VLESS_FINGERPRINT": "chrome",
    "VLESS_PUBLIC_KEY": "548I0GTHLzkd0NomvWWUKwIHTJPm3BIOi2gPjJRbS2A",
    "VLESS_SHORT_ID": "deadbeef",
    "VLESS_FLOW": "xtls-rprx-vision",
    "VLESS_PER_USER": False,
    "VLESS_XHTTP_ENABLED": False,
    "EXTRA_SINGBOX_OUTBOUNDS": "",
    "SUB_URLTEST_URL": "",
    "BRAND_NAME": "K.O. Gateway",
}


class _Cfg:
    def __getattr__(self, name):
        return CFG.get(name, "")


def test_bypass_list_covers_banks_marketplaces_and_max():
    packages = sg.android_vpn_bypass_packages()
    for required in (
        "ru.sberbankmobile",
        "com.idamob.tinkoff.android",
        "ru.alfabank.mobile.android",
        "ru.vtb24.mobilebanking.android",
        "ru.ozon.app.android",
        "com.wildberries.ru",
        "ru.oneme.app",
        "ru.rostel",
        "ru.gazprombank.android.mobilebank.app",
    ):
        assert required in packages, required
    assert len(packages) == len(set(packages)), "список без дублей"


def test_bypass_list_extends_from_config_without_duplicates():
    cfg = _Cfg()
    cfg.ANDROID_VPN_BYPASS = "ru.example.bank; com.example.shop"
    packages = sg.android_vpn_bypass_packages(cfg)
    assert packages[-2:] == ["ru.example.bank", "com.example.shop"]
    assert packages.count("ru.sberbankmobile") == 1


def test_android_profile_routes_bypass_packages_directly():
    profile = json.loads(
        sg.build_smart_subscription(
            "android",
            "K.O. Gateway",
            cfg=_Cfg(),
            wdtt_link="wdtt://9.9.9.9:56000:56001:9000:pw:h1",
        )
    )
    rules = profile["route"]["rules"]
    bypass = next(r for r in rules if r.get("package_name") and r.get("outbound") == "direct")
    assert "ru.oneme.app" in bypass["package_name"]
    assert "ru.ozon.app.android" in bypass["package_name"]
    # Правило обхода должно стоять раньше остальных правил по пакетам,
    # иначе трафик банка уйдёт в ru-маршрут.
    bypass_index = rules.index(bypass)
    for rule in rules[bypass_index + 1:]:
        assert rule.get("package_name") != bypass["package_name"]


def test_ios_profile_keeps_no_android_package_rules():
    profile = json.loads(
        sg.build_smart_subscription(
            "ios",
            "K.O. Gateway",
            cfg=_Cfg(),
            wdtt_link="wdtt://9.9.9.9:56000:56001:9000:pw:h1",
        )
    )
    assert not any(rule.get("package_name") for rule in profile["route"]["rules"])
