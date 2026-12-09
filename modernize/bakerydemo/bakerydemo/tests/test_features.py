"""기능 중심 테스트 — 2022 원본이 실제로 내는 값을 고정한다(notes/contract.md의 F1~F10).

정답은 `tests/golden/`(원본 환경에서 잰 값)과, 이 파일에 직접 적은 값(notes/checklist.md의 값)이다.
기준점 커밋(baseline-upgrade) 뒤에는 이 파일과 golden/을 고치지 않는다.
"""
import json
import os

from django.core import mail
from django.test import Client

try:  # Wagtail 3 이상
    from wagtail.models import Page
except ImportError:  # 원본(Wagtail 2.16)
    from wagtail.core.models import Page
from wagtail.images.models import Image
from wagtail.contrib.forms.models import FormSubmission

from bakerydemo.tests import support as S


def golden(name):
    with open(os.path.join(S.GOLDEN_DIR, name + '.json'), encoding='utf-8') as f:
        return json.load(f)


class FeatureTests(S.BakeryTestCase):
    def setUp(self):
        self.client = Client()

    def html(self, url, **kw):
        response = self.client.get(url, **kw)
        self.assertEqual(response.status_code, 200, url)
        return response.content.decode()

    # --- 메뉴 -------------------------------------------------------------

    # 메뉴: 홈과 위 메뉴로 모든 화면에 간다
    def test_f1_menu_reaches_every_screen(self):
        home = self.html('/')
        self.assertEqual(S.h1_text(home), 'Welcome to the Wagtail Bakery!')
        menu = S.menu_links(home)
        self.assertEqual([list(item) for item in menu], [
            ['/breads/', 'Breads'], ['/locations/', 'Locations'], ['/blog/', 'Blog'],
            ['/gallery/', 'Gallery'], ['/contact-us/', 'Contact Us'], ['/about/', 'About'],
        ])
        for href, _label in menu:
            self.assertEqual(self.client.get(href).status_code, 200, href)

    # 메뉴: 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
    def test_f1_menu_mobile_toggle_markup(self):
        # 단추가 접는 동작(collapse)으로 메뉴 요소(main-navigation)를 가리킨다. 실제 접기는 브라우저 JS가 한다.
        self.assertEqual(S.menu_toggle(self.html('/')), ['collapse', 'main-navigation', True])

    # --- 블로그 -----------------------------------------------------------

    # 블로그: 글 목록의 순서가 그대로이다
    def test_f2_blog_list_order(self):
        self.assertEqual(S.blog_titles(self.html('/blog/')), [
            'The Great Icelandic Baking Show', 'Desserts with Benefits', 'Bread and Circuses',
            'The Joy of (Baking) Soda', 'The Greatest Thing Since Sliced Bread', 'Tracking Wild Yeast',
        ])

    # 블로그: 태그를 누르면 그 태그의 글만 남는다
    def test_f2_blog_tag_filters(self):
        blog = self.html('/blog/')
        tags = S.blog_tag_links(blog)
        self.assertEqual(tags, golden('blog')['tags'])
        expected = golden('blog_by_tag')
        for tag in tags:
            self.assertEqual(S.blog_titles(self.html(tag, follow=True)), expected[tag], tag)
        # 눈으로 확인한 값: yeast 태그는 글 3개
        self.assertEqual(S.blog_titles(self.html('/blog/tags/yeast', follow=True)),
                         ['Tracking Wild Yeast', 'Bread and Circuses', 'The Joy of (Baking) Soda'])

    # --- 빵 ---------------------------------------------------------------

    # 빵: 빵마다 원산지와 종류가 보인다
    def test_f3_breads_origin_and_type(self):
        cards = S.bread_cards(self.html('/breads/'))
        self.assertEqual(cards, golden('breads'))
        self.assertEqual(len(cards), 11)
        self.assertIn(['Bolani', 'Afghanistan', 'Flatbread'], cards)
        self.assertIn(['Bhakri', 'India Pakistan', 'Unleavened Flatbread'], cards)  # 원산지가 둘인 빵

    # --- 매장 -------------------------------------------------------------

    # 매장: 매장 목록과 영업시간이 그대로이다(제목과 주소가 어긋난 값 포함)
    def test_f4_locations_list_and_hours(self):
        locations = S.location_cards(self.html('/locations/'))
        self.assertEqual(locations, golden('locations'))
        self.assertIn(['Hof', '/locations/new-york/'], locations)  # 어긋난 값 그대로
        hours = golden('location_pages')
        for _title, href in locations:
            self.assertEqual(S.location_hours(self.html(href)), hours[href]['hours'], href)

    def _status(self, y, m, d, hh, mm, href='/locations/reykjavik/'):
        with S.freeze(y, m, d, hh, mm):
            return S.location_status(self.html(href))

    # 매장: 영업 상태 문구가 열린 시각에 'open'이다 (Reykjavik 월요일 09:00~18:00, 2026-12-07은 월요일)
    def test_f4_location_status_open_inside_hours(self):
        self.assertEqual(self._status(2026, 12, 7, 12, 0), 'open')

    # 매장: 영업 상태 문구가 시작·마감 경계에서 그대로이다(경계 포함, 한 칸 밖은 닫힘)
    def test_f4_location_status_boundaries(self):
        self.assertEqual(self._status(2026, 12, 7, 9, 0), 'open')
        self.assertEqual(self._status(2026, 12, 7, 8, 59), 'closed')
        self.assertEqual(self._status(2026, 12, 7, 18, 0), 'open')
        self.assertEqual(self._status(2026, 12, 7, 18, 1), 'closed')

    # 매장: 영업 상태 문구가 요일마다 다르다 (수요일은 06:00부터, 월요일은 09:00부터, 일요일은 쉼)
    def test_f4_location_status_depends_on_weekday(self):
        self.assertEqual(self._status(2026, 12, 9, 7, 0), 'open')      # 수요일 07:00 — 월요일이면 닫힘
        self.assertEqual(self._status(2026, 12, 7, 7, 0), 'closed')    # 월요일 07:00
        self.assertEqual(self._status(2026, 12, 13, 12, 0), 'closed')  # 일요일(쉬는 날)

    # 매장: 원본의 알려진 동작 — 화요일 · 목요일은 영업시간 안이어도 항상 닫힘으로 나온다.
    # 코드가 요일 약어를 `TUE` · `THU`로 만들어 선택지 값 `TUES` · `THUR`과 비교하기 때문이다
    # (locations/models.py의 is_open, locations/choices.py). 「그대로」가 목표라 이 동작을 고정한다.
    def test_f4_location_status_tuesday_and_thursday_always_closed(self):
        self.assertEqual(self._status(2026, 12, 8, 12, 0), 'closed')   # 화요일 12:00 (시간표는 09:00~20:00)
        self.assertEqual(self._status(2026, 12, 10, 12, 0), 'closed')  # 목요일 12:00 (시간표는 09:00~22:00)

    # --- 검색 -------------------------------------------------------------

    # 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
    def test_f5_search_results(self):
        expected = golden('search')
        for query, results in expected.items():
            self.assertEqual(S.search_results(self.html('/search/?q=' + query)), results, query)
        # 'bread' 검색의 기대값은 원본(Wagtail 2.16)의 6건에서 Bagel을 뺀 5건이다. 원본의 DB 검색이 id가 같은
        # 이미지(id 39 'Rye Bread')를 빵 페이지 39번 Bagel의 일치로 잘못 인식한 오탐이었고(Bagel에는 bread가 없다),
        # Wagtail 8에서 사라졌다. 사람이 승인해 이 값만 바꿨다(notes/contract.md 「기대값 변경」).
        self.assertEqual(len(expected['bread']), 5)
        self.assertNotIn(['/breads/bagel/', 'Bagel'], expected['bread'])
        self.assertEqual(len(expected['iceland']), 7)
        self.assertEqual(len(expected['yeast']), 1)
        self.assertEqual(expected['zzzzqq'], [])

    # 검색: 검색어가 없으면 결과가 비어 있다
    def test_f5_search_without_query(self):
        self.assertEqual(S.search_results(self.html('/search/')), golden('search_empty'))

    # --- 문의 -------------------------------------------------------------

    # 문의: 문의 화면에 입력 칸이 그대로 있다
    def test_f6_contact_form_fields(self):
        html = self.html('/contact-us/')
        for name in ['subject', 'your_name', 'your_email', 'purpose', 'body']:
            self.assertIn('name="%s"' % name, html)

    # 문의: 문의를 보내면 감사 화면이 뜨고 문의가 저장되고 메일이 간다
    def test_f6_contact_submit_shows_thanks(self):
        before = FormSubmission.objects.count()  # 예제 데이터에 1건이 이미 있다
        response = self.client.post('/contact-us/', {
            'subject': '안녕하세요', 'your_name': '홍길동', 'your_email': 'a@example.com',
            'purpose': 'Comment', 'body': '문의 내용',
        })
        self.assertEqual(response.status_code, 200)
        html = response.content.decode()
        self.assertIn("We've received your message and will get back to you shortly.", html.replace('&#x27;', "'").replace('&#39;', "'"))
        self.assertEqual(FormSubmission.objects.count(), before + 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['us@example.com'])
        self.assertEqual(mail.outbox[0].subject, 'Contact message from Wagtail Demo site')

    # 문의: 빠진 칸이 있으면 감사 화면이 뜨지 않고 저장되지 않는다
    def test_f6_contact_invalid_is_not_saved(self):
        before = FormSubmission.objects.count()
        response = self.client.post('/contact-us/', {'subject': '', 'your_name': 'x', 'your_email': 'bad'})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("We've received your message", response.content.decode().replace('&#x27;', "'"))
        self.assertEqual(FormSubmission.objects.count(), before)
        self.assertEqual(len(mail.outbox), 0)

    # --- 외부 연동 API ----------------------------------------------------

    def api(self, url):
        response = self.client.get(url)
        return response.status_code, json.loads(response.content)

    # 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로이다
    def test_f7_api_pages(self):
        expected = golden('api')
        for key, url in [('pages', '/api/v2/pages/'), ('pages_p2', '/api/v2/pages/?offset=20')]:
            status, body = self.api(url)
            self.assertEqual((status, body), (expected[key]['status'], expected[key]['json']), url)
        self.assertEqual(expected['pages']['json']['meta']['total_count'], 30)  # 눈으로 확인한 값

    # 외부 연동 API: 페이지 종류별 필드(fields=*)의 이름과 값이 그대로이다
    def test_f7_api_pages_by_type_with_fields(self):
        expected = golden('api')
        for key, url in [('breads', '/api/v2/pages/?type=breads.BreadPage&fields=*'),
                         ('locations', '/api/v2/pages/?type=locations.LocationPage&fields=*'),
                         ('blog', '/api/v2/pages/?type=blog.BlogPage&fields=*')]:
            status, body = self.api(url)
            self.assertEqual((status, body), (expected[key]['status'], expected[key]['json']), url)

    # 외부 연동 API: 한 번에 20개를 넘게 달라는 요청은 거절한다
    def test_f7_api_limit_error(self):
        status, body = self.api('/api/v2/pages/?limit=50')
        self.assertEqual(status, 400)
        self.assertEqual(body, {'message': 'limit cannot be higher than 20'})

    # 외부 연동 API: /api/v2/images/ 응답의 항목 이름과 값이 그대로이다
    def test_f8_api_images(self):
        expected = golden('api')
        for key, url in [('images', '/api/v2/images/'), ('images_p2', '/api/v2/images/?offset=20')]:
            status, body = self.api(url)
            self.assertEqual((status, body), (expected[key]['status'], expected[key]['json']), url)
        self.assertEqual(expected['images']['json']['meta']['total_count'], 37)

    # --- 데이터 -----------------------------------------------------------

    # 데이터: DB의 페이지와 이미지가 그대로다
    def test_f9_data_counts(self):
        expected = golden('data')
        self.assertEqual(Page.objects.count(), 31)
        self.assertEqual(Image.objects.count(), 37)
        self.assertEqual(Page.objects.count(), expected['pages'])
        self.assertEqual(Image.objects.count(), expected['images'])
        from django.contrib.contenttypes.models import ContentType
        by_type = {}
        for ct in ContentType.objects.filter(app_label__in=['base', 'blog', 'breads', 'locations']):
            n = Page.objects.filter(content_type=ct).count()
            if n:
                by_type['%s.%s' % (ct.app_label, ct.model)] = n
        self.assertEqual(by_type, expected['by_type'])

    # --- 체크리스트에 없던 기능(분석에서 더함) ------------------------------

    # 갤러리: /gallery/가 열린다
    def test_f10_gallery(self):
        html = self.html('/gallery/')
        self.assertEqual(S.h1_text(html), golden('gallery')['h1'])

    # 사이트맵: /sitemap.xml의 주소 목록이 그대로이다
    def test_f10_sitemap(self):
        import re
        xml = self.html('/sitemap.xml')
        self.assertEqual(re.findall(r'<loc>(.*?)</loc>', xml), golden('sitemap'))
