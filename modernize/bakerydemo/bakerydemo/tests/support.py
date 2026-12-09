"""기능 중심 테스트 지원 — 예제 데이터를 임시 DB에 적재한다. bakerydemodb · bakerydemo/media에는 쓰지 않는다."""
import io
import os
import shutil
import tempfile

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

try:  # Wagtail 3 이상
    from wagtail.models import Page, Site
except ImportError:  # 원본(Wagtail 2.16)
    from wagtail.core.models import Page, Site

FIXTURES_DIR = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')
GOLDEN_DIR = os.path.join(os.path.dirname(__file__), 'golden')


def load_bakery_data():
    """`load_initial_data` 명령과 같은 순서로 예제 데이터를 넣는다(미디어 복사만 임시 폴더로)."""
    if Site.objects.filter(hostname='localhost').exists():
        Site.objects.get(hostname='localhost').delete()
    if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
        Page.objects.get(title='Welcome to your new Wagtail site!').delete()
    call_command('loaddata', os.path.join(FIXTURES_DIR, 'bakerydemo.json'), verbosity=0)
    call_command('update_index', verbosity=0, stdout=io.StringIO(), stderr=io.StringIO())


class BakeryTestCase(TestCase):
    """예제 데이터가 들어 있는 임시 DB와 임시 MEDIA_ROOT에서 도는 테스트의 바탕."""

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp(prefix='bakery-media-')
        shutil.copytree(os.path.join(FIXTURES_DIR, 'media'), os.path.join(cls._media, 'm'))
        cls._override = override_settings(MEDIA_ROOT=os.path.join(cls._media, 'm'))
        cls._override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        load_bakery_data()


# ---------------------------------------------------------------------------
# 화면에서 값을 읽는 함수 — 사용자에게 보이는 글자 · 순서 · 주소만 읽는다(구현은 보지 않는다).
# ---------------------------------------------------------------------------
import datetime as _dt
import re
from html import unescape


def _text(fragment):
    return re.sub(r'\s+', ' ', unescape(re.sub(r'<[^>]+>', ' ', fragment))).strip()


def h1_text(html):
    found = re.findall(r'<h1[^>]*>(.*?)</h1>', html, re.S)
    return _text(found[0]) if found else None


def menu_links(html):
    """주 메뉴(`#main-navigation`)의 (주소, 글자) 목록."""
    start = html.index('id="main-navigation"')
    nav = html[start:html.index('</nav>', start)]
    return [(href, _text(label)) for href, label in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', nav, re.S)]


def menu_toggle(html):
    """좁은 화면의 ☰ 단추: (data-toggle, data-target, 가리키는 요소가 있는가)."""
    m = re.search(r'<button[^>]*class="navbar-toggle[^"]*"[^>]*>', html)
    tag = m.group(0)
    toggle = re.search(r'data-toggle="([^"]*)"', tag).group(1)
    target = re.search(r'data-target="#([^"]*)"', tag).group(1)
    return [toggle, target, ('id="%s"' % target) in html]


def blog_titles(html):
    return [_text(t) for t in re.findall(r'class="blog-list-title">(.*?)</h2>', html, re.S)]


def blog_tag_links(html):
    return re.findall(r'href="(/blog/tags/[^"]+)"', html)


def bread_cards(html):
    cards = []
    for block in re.split(r'<h2>', html)[1:]:
        title = _text(block.split('</h2>')[0])
        origin = re.search(r'<span>Origin</span>(.*?)</li>', block, re.S)
        kind = re.search(r'<span>Type</span>(.*?)</li>', block, re.S)
        if origin and kind:
            cards.append([title, _text(origin.group(1)), _text(kind.group(1))])
    return cards


def location_cards(html):
    """매장 목록: [제목, 주소] 순서."""
    return [[_text(title), href] for href, title in re.findall(
        r'<a href="(/locations/[^"]+/)">\s*<h1 class="location-list-title">.*?<span class="title">(.*?)</span>', html, re.S)]


def location_status(html):
    if 'This location is currently open' in html:
        return 'open'
    if 'Sorry, this location is currently closed' in html:
        return 'closed'
    return None


def location_hours(html):
    """영업시간 줄: `datetime` 속성 값과 닫힌 날 표시."""
    return re.findall(r'<time[^>]*datetime="([^"]+)"', html)


def search_results(html):
    out = []
    for block in re.findall(r'<h4>(.*?)</h4>', html, re.S):
        links = re.findall(r'<a href="([^"]+)">(.*?)</a>', block, re.S)
        if links:
            out.append([links[-1][0], _text(links[-1][1])])
    return out


class FrozenDatetime(_dt.datetime):
    """`datetime.now()`를 고정하는 대체 클래스(영업 상태 문구가 시간에 따라 달라지므로)."""
    _frozen = None

    @classmethod
    def now(cls, tz=None):
        return cls._frozen


def freeze(year, month, day, hour, minute):
    """locations.models가 쓰는 `datetime`을 이 시각으로 고정하는 패치를 돌려준다(with 문에서 쓴다)."""
    from unittest import mock
    FrozenDatetime._frozen = FrozenDatetime(year, month, day, hour, minute)
    return mock.patch('bakerydemo.locations.models.datetime', FrozenDatetime)
