from django.core.cache import cache
from django.http import HttpResponse
from rest_framework.exceptions import ParseError
from rest_framework.parsers import JSONParser


class ObjectJSONParser(JSONParser):
    def parse(self, stream, media_type=None, parser_context=None):
        data = super().parse(stream, media_type, parser_context)
        if not isinstance(data, dict):
            raise ParseError('Send a JSON object.')
        return data


def admin_login_limit(get_response):
    def middleware(request):
        if request.method == 'POST' and request.path_info == '/admin/login/':
            key = 'admin-login:' + request.META.get('REMOTE_ADDR', 'unknown')
            if cache.add(key, 1, timeout=60):
                count = 1
            else:
                try:
                    count = cache.incr(key)
                except ValueError:
                    count = 1
            if count > 10:
                return HttpResponse('Try again in one minute.', status=429, headers={'Retry-After': '60'})
        return get_response(request)
    return middleware
